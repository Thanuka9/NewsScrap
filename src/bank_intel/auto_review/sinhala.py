"""Sinhala side of the shadow reviewer, prepared 9 Dec 2026; trains once editor labels exist.

The Sinhala pilot (pilots/sinhala_news) writes each day's articles and a policy_review.csv
that an editor labels KEEP / NOISE / UNSURE. This module learns those labels the way the
English shadow learns the signed review, but with character n-grams: the pilot's own
benchmark (7-8 Dec 2026) found terms plus TF-IDF beat SinBERT, and the English embedding
model does not read Sinhala. It reads the pilot's files and writes only its own model and
a shadow file beside the day's collection; it never touches the English pipeline.
"""
from __future__ import annotations

import csv
from datetime import datetime
import json
from pathlib import Path
import pickle

import numpy as np
from scipy import sparse
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

RUNS = Path('pilots/sinhala_news/runs')
MODEL_DIR = Path('data/processed/auto_review/sinhala')
MODEL_FILE = MODEL_DIR / 'model.pkl'
META_FILE = MODEL_DIR / 'model.json'
SHADOW_FILE = 'auto_review_sinhala.csv'
# Before this many labels a model would only memorise a few days.
MIN_LABELS = 150
MIN_KEEP = 20
BODY_CHARS = 1500


def shadow_days(runs: Path | None = None) -> dict[str, Path]:
    """Latest collection run per shadow date, from the pilot's shadow log."""
    runs = runs or RUNS
    log = runs / 'shadow_log.jsonl'
    days: dict[str, Path] = {}
    if not log.exists():
        return days
    for line in log.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        entry = json.loads(line)
        run = runs / str(entry.get('collection_run') or '')
        if entry.get('date') and (run / 'policy_review.csv').exists():
            days[entry['date']] = run
    return days


def day_rows(run: Path, day: str) -> list[dict]:
    articles = json.loads((run / 'articles.json').read_text(encoding='utf-8'))
    bodies = {a.get('id'): str(a.get('body') or '')[:BODY_CHARS] for a in articles}
    with (run / 'policy_review.csv').open(encoding='utf-8-sig', newline='') as stream:
        review = list(csv.DictReader(stream))
    rows = []
    for r in review:
        label = str(r.get('label') or '').strip().upper()
        rows.append({
            'day': day, 'id': r.get('id', ''), 'url': r.get('url', ''), 'publisher': r.get('publisher', ''),
            'title': r.get('title', ''), 'body': bodies.get(r.get('id'), ''),
            'policy_review': r.get('policy_review', ''), 'policy_reasons': r.get('policy_reasons', ''),
            'tfidf_keep_score': r.get('tfidf_keep_score', ''), 'terms': r.get('terms', ''),
            'label': label if label in ('KEEP', 'NOISE') and str(r.get('reviewer') or '').strip() else '',
            'critical': str(r.get('critical') or '').strip().lower() == 'yes',
        })
    return rows


def labelled_rows(runs: Path | None = None) -> list[dict]:
    rows = []
    for day, run in sorted(shadow_days(runs).items()):
        rows.extend(r for r in day_rows(run, day) if r['label'])
    return rows


def status(runs: Path | None = None) -> dict:
    rows = labelled_rows(runs)
    keep = sum(r['label'] == 'KEEP' for r in rows)
    days = shadow_days(runs)
    return {'shadow_days': len(days), 'labelled_days': len({r['day'] for r in rows}), 'labels': len(rows),
            'keep': keep, 'can_train': len(rows) >= MIN_LABELS and keep >= MIN_KEEP,
            'needed': {'labels': MIN_LABELS, 'keep': MIN_KEEP}, 'model': MODEL_FILE.exists()}


def _number(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return -1.0


class SinhalaModel:
    """Character n-grams of title and body plus the pilot's own policy evidence."""

    def _features(self, rows):
        return [{f"publisher={r['publisher']}": 1.0, f"policy_review={r['policy_review']}": 1.0,
                 'tfidf_keep_score': _number(r['tfidf_keep_score']),
                 **{f'reason={x.strip()}': 1.0 for x in str(r['policy_reasons']).split(',') if x.strip()},
                 **{f'term={x.strip()}': 1.0 for x in str(r['terms']).split(',') if x.strip()}} for r in rows]

    def _matrix(self, rows, fit=False):
        titles = [r['title'] for r in rows]
        bodies = [r['body'] for r in rows]
        feats = self._features(rows)
        if fit:
            self.title = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 5), min_df=2, sublinear_tf=True)
            self.body = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 4), min_df=2, sublinear_tf=True,
                                        max_features=80000)
            self.dv = DictVectorizer()
            return sparse.hstack([self.title.fit_transform(titles), self.body.fit_transform(bodies) * 0.7,
                                  self.dv.fit_transform(feats)]).tocsr()
        return sparse.hstack([self.title.transform(titles), self.body.transform(bodies) * 0.7,
                              self.dv.transform(feats)]).tocsr()

    def fit(self, rows):
        self.lr = LogisticRegression(C=2.0, class_weight='balanced', max_iter=4000)
        self.lr.fit(self._matrix(rows, fit=True), [r['label'] == 'KEEP' for r in rows])
        return self

    def predict_proba(self, rows):
        return self.lr.predict_proba(self._matrix(rows))[:, 1]


def train(runs: Path | None = None) -> dict:
    state = status(runs)
    if not state['can_train']:
        raise RuntimeError(f"Not enough editor labels yet: {state['labels']} labels, {state['keep']} KEEP "
                           f"(need {MIN_LABELS} and {MIN_KEEP}).")
    rows = labelled_rows(runs)
    days = sorted({r['day'] for r in rows})
    # Forward in time: each later day scored by a model trained on the days before it.
    y_all, p_all = [], []
    for day in days[max(1, len(days) // 2):]:
        train_rows = [r for r in rows if r['day'] < day]
        test_rows = [r for r in rows if r['day'] == day]
        if len({r['label'] for r in train_rows}) < 2:
            continue
        p_all.extend(SinhalaModel().fit(train_rows).predict_proba(test_rows))
        y_all.extend(r['label'] == 'KEEP' for r in test_rows)
    y, p = np.array(y_all), np.array(p_all)
    # Recall first: the threshold keeps at least 95% of forward KEEP stories.
    threshold = 0.5
    if y.sum():
        for t in np.linspace(0.95, 0.02, 94):
            if (p[y] >= t).mean() >= 0.95:
                threshold = round(float(t), 3)
                break
    model = SinhalaModel().fit(rows)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    with MODEL_FILE.open('wb') as stream:
        pickle.dump(model, stream)
    meta = {'trained_at': datetime.now().isoformat(timespec='seconds'), 'days': [days[0], days[-1]],
            'labels': len(rows), 'keep': int(sum(r['label'] == 'KEEP' for r in rows)), 'threshold': threshold,
            'forward_recall': round(float((p[y] >= threshold).mean()), 3) if y.sum() else None,
            'forward_queue_per_day': round(float((p >= threshold).sum()) / max(1, len(days) - len(days) // 2), 1)}
    META_FILE.write_text(json.dumps(meta, indent=2), encoding='utf-8')
    return meta


def shadow(day: str, runs: Path | None = None) -> Path:
    """Score the day's collection beside the pilot's policy; writes auto_review_sinhala.csv there."""
    run = shadow_days(runs).get(day)
    if run is None:
        raise FileNotFoundError(f'No Sinhala shadow run logged for {day}')
    with MODEL_FILE.open('rb') as stream:
        model = pickle.load(stream)
    meta = json.loads(META_FILE.read_text(encoding='utf-8'))
    rows = day_rows(run, day)
    p = model.predict_proba(rows)
    path = run / SHADOW_FILE
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=['id', 'url', 'publisher', 'title', 'decision', 'confidence',
                                                    'policy_review'])
        writer.writeheader()
        for r, s in sorted(zip(rows, p), key=lambda x: -x[1]):
            writer.writerow({'id': r['id'], 'url': r['url'], 'publisher': r['publisher'], 'title': r['title'],
                             'decision': 'KEEP' if s >= meta['threshold'] else 'NOISE',
                             'confidence': round(float(s), 4), 'policy_review': r['policy_review']})
    return path
