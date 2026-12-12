"""Second look at FinBERT's drops: a word-and-phrase model sends likely keeps to review.

FinBERT decides keep or drop. A TF-IDF + logistic regression model, trained on the editor's
sent editions, reads every article the decision step excluded; when it is confident the editor
would keep it, the article goes to the review queue (reason SECOND_LOOK_TFIDF_REVIEW). It never
includes anything by itself, and the later checks (date window, aliases, already sent, late
news) still apply.

Tested 3 Dec 2026 on 944 articles no model had seen (27 Nov-1 Dec): it recovered 8 of the 16
stories the editor kept that FinBERT dropped (recall 0.890 -> 0.945) for about 10 extra
articles a day (scripts/evaluate_stage_a_rescue.py, data/review/stage_a_support/).
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REASON = 'SECOND_LOOK_TFIDF_REVIEW'
MODEL_FILE = 'model.joblib'
# Exclusions the second look leaves alone: a superseded quote or an intraday update is
# covered by the day's close, and an unreadable article cannot be reviewed.
KEEP_EXCLUDED = {'INTRADAY_MARKET_UPDATE', 'RUPEE_QUOTE_SUPERSEDED_BY_CLOSE', 'INSUFFICIENT_EXTRACTION'}
_LOADED: dict = {}


def text_for(article: dict) -> str:
    """Headline twice (it carries the subject), then the opening of the body."""
    headline = str(article.get('headline') or '')
    body = str(article.get('body') or article.get('article_text') or article.get('summary') or '')
    return (headline + ' . ') * 2 + body[:2000]


def settings(root: Path = ROOT) -> dict:
    import yaml
    config = yaml.safe_load((root / 'config/intelligence/ml.yaml').read_text(encoding='utf-8'))
    return dict(config.get('second_look') or {})


def load(root: Path = ROOT):
    """The trained model and its threshold, or None when switched off or not trained."""
    if os.environ.get('NEWS_SECOND_LOOK', '1') == '0':
        return None
    cfg = settings(root)
    if not cfg.get('enabled'):
        return None
    path = root / str(cfg.get('model_path') or '') / MODEL_FILE
    if not path.is_file():
        return None
    key = (str(path), path.stat().st_mtime)
    if key not in _LOADED:
        import joblib
        _LOADED.clear()
        _LOADED[key] = joblib.load(path)
    bundle = dict(_LOADED[key])
    bundle['threshold'] = float(cfg.get('threshold', bundle.get('threshold', 0.5)))
    return bundle


def scores(articles: list[dict], bundle) -> list[float]:
    if not bundle or not articles:
        return [0.0] * len(articles)
    matrix = bundle['vectorizer'].transform([text_for(a) for a in articles])
    return [float(p) for p in bundle['model'].predict_proba(matrix)[:, 1]]


def apply(assessment: dict, score: float, threshold: float) -> dict:
    """Send an excluded article to review when the word model is confident the editor keeps it."""
    result = dict(assessment)
    result['second_look_score'] = round(float(score), 4)
    if result.get('decision') == 'EXCLUDE' and str(result.get('reason') or '') not in KEEP_EXCLUDED and score >= threshold:
        result['second_look_excluded_reason'] = result.get('reason', '')
        result.update(decision='REVIEW', reason=REASON)
    return result
