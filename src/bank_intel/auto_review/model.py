"""Include/exclude and section models for the shadow reviewer.

Candidates (compared forward in time by evaluate.py):
  text   - TF-IDF on headline and body plus the pipeline's own evidence, logistic regression
  embed  - local transformer embeddings plus the same evidence, gradient boosting
  text+emb - the text model with the embedding as extra columns
  blend  - average of text+emb and embed
"""
from __future__ import annotations

import re

import numpy as np
from scipy import sparse
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from . import embed

CATEGORICAL = ('source_name', 'pipeline_decision', 'pipeline_reason', 'pipeline_section', 'category',
               'legacy_decision', 'legacy_reason', 'previous_send_status', 'late_news_status',
               'model_label_reported', 'model_operational_keep', 'model_stage_b_label', 'ml_action',
               'ranker_suggestion', 'importance')


def number(value, default=-1.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def structured(row: dict) -> dict:
    out = {f'{c}={row.get(c, "")}': 1.0 for c in CATEGORICAL}
    out[f"decision_reason={row.get('pipeline_decision', '')}|{row.get('pipeline_reason', '')}"] = 1.0
    for issue in filter(None, str(row.get('evidence_issues') or '').split(';')):
        out[f'issue={issue}'] = 1.0
    prior = str(row.get('prior_match') or '')
    out['prior_match'] = float(bool(prior))
    out['prior_match_count'] = float(prior.count(' | ') + 1 if prior else 0)
    for tag in re.findall(r'\(([^)]{3,60})\)', prior):
        out[f'prior_kind={tag.lower()}'] = 1.0
    score = number(row.get('ranker_score'))
    out['ranker_score'] = score
    out['ranker_missing'] = float(score == -1.0)
    lag = number(row.get('publication_lag_days'), 0.0)
    out['lag'] = max(-2.0, min(lag, 10.0))
    out['has_event'] = float(number(row.get('has_event'), 0.0))
    out['body_short'] = float(len(str(row.get('body') or '')) < 200)
    for key, value in row.items():
        if key.startswith('ctx_'):
            out[key] = float(value)
    return out


class TextModel:
    def __init__(self, C: float = 2.0, embedding: str | None = None, embedding_weight: float = 1.0):
        self.C = C
        self.embedding = embedding
        self.embedding_weight = embedding_weight

    def _matrix(self, rows, fit=False):
        heads = [r.get('headline', '') for r in rows]
        bodies = [str(r.get('body') or '')[:1200] for r in rows]
        feats = [structured(r) for r in rows]
        if fit:
            self.head = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)
            self.head_chars = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), min_df=3, sublinear_tf=True,
                                              max_features=60000)
            self.body = TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True, max_features=60000)
            self.dv = DictVectorizer()
            parts = [self.head.fit_transform(heads), self.head_chars.fit_transform(heads),
                     self.body.fit_transform(bodies) * 0.7, self.dv.fit_transform(feats)]
        else:
            parts = [self.head.transform(heads), self.head_chars.transform(heads),
                     self.body.transform(bodies) * 0.7, self.dv.transform(feats)]
        if self.embedding:
            vectors = embed.encode([embed.article_text(r) for r in rows], self.embedding)
            parts.append(sparse.csr_matrix(vectors * self.embedding_weight))
        return sparse.hstack(parts).tocsr()

    def fit(self, rows, y):
        self.lr = LogisticRegression(C=self.C, class_weight='balanced', max_iter=4000)
        self.lr.fit(self._matrix(rows, fit=True), y)
        return self

    def predict_proba(self, rows):
        return self.lr.predict_proba(self._matrix(rows))[:, 1]


class EmbedModel:
    def __init__(self, name: str = 'bge-base', components: int = 64):
        self.name = name
        self.components = components

    def _matrix(self, rows, fit=False):
        from sklearn.decomposition import PCA
        vectors = embed.encode([embed.article_text(r) for r in rows], self.name)
        feats = [structured(r) for r in rows]
        if fit:
            self.dv = DictVectorizer(sparse=False)
            dense = self.dv.fit_transform(feats)
            self.pca = PCA(n_components=self.components, random_state=7).fit(vectors)
        else:
            dense = self.dv.transform(feats)
        return np.hstack([self.pca.transform(vectors), dense]).astype(np.float32)

    def fit(self, rows, y):
        y = np.asarray(y)
        weight = np.where(y == 1, (y == 0).sum() / max(1, (y == 1).sum()), 1.0)
        self.gb = HistGradientBoostingClassifier(max_iter=500, learning_rate=0.05, max_leaf_nodes=31,
                                                 l2_regularization=1.0, early_stopping=True,
                                                 validation_fraction=0.15, n_iter_no_change=30, random_state=7)
        self.gb.fit(self._matrix(rows, fit=True), y, sample_weight=weight)
        return self

    def predict_proba(self, rows):
        return self.gb.predict_proba(self._matrix(rows))[:, 1]


class BlendModel:
    def __init__(self, name: str = 'bge-base', weight: float = 0.5):
        self.parts = [TextModel(embedding=name), EmbedModel(name)]
        self.weight = weight

    def fit(self, rows, y):
        for part in self.parts:
            part.fit(rows, y)
        return self

    def predict_proba(self, rows):
        a, b = (p.predict_proba(rows) for p in self.parts)
        return self.weight * a + (1 - self.weight) * b


class SectionModel:
    """Which of the five sections an included story belongs to."""

    def fit(self, rows, sections):
        self.head = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
        self.body = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, max_features=40000)
        self.dv = DictVectorizer()
        self.lr = LogisticRegression(C=4.0, max_iter=4000)
        self.lr.fit(self._matrix(rows, fit=True), sections)
        return self

    def _matrix(self, rows, fit=False):
        heads = [r.get('headline', '') for r in rows]
        bodies = [str(r.get('body') or '')[:1200] for r in rows]
        feats = [{f"pipeline_section={r.get('pipeline_section', '')}": 1.0, f"category={r.get('category', '')}": 1.0,
                  f"source={r.get('source_name', '')}": 1.0} for r in rows]
        if fit:
            return sparse.hstack([self.head.fit_transform(heads), self.body.fit_transform(bodies) * 0.6,
                                  self.dv.fit_transform(feats) * 2]).tocsr()
        return sparse.hstack([self.head.transform(heads), self.body.transform(bodies) * 0.6,
                              self.dv.transform(feats) * 2]).tocsr()

    def predict(self, rows):
        return self.lr.predict(self._matrix(rows))


def make(kind: str):
    if kind == 'text':
        return TextModel()
    if kind.startswith('text+emb:'):
        return TextModel(embedding=kind.split(':', 1)[1])
    if kind.startswith('embed:'):
        return EmbedModel(kind.split(':', 1)[1])
    if kind.startswith('blend:'):
        return BlendModel(kind.split(':', 1)[1])
    raise ValueError(kind)
