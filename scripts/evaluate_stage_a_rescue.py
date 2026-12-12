"""Second look for FinBERT's drops: send to review what k-NN or TF-IDF strongly says the editor keeps.

    python scripts/evaluate_stage_a_rescue.py

Uses the cached FinBERT scores and vectors from evaluate_stage_a_support.py. FinBERT's decision
stands; an article it drops is sent to the review queue when the editor kept most of its nearest
earlier articles (k-NN) or the word model is confident (TF-IDF). Thresholds are chosen on the fit
days (the editor's extra reading is capped), then judged on the unseen test days.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'src')]
from evaluate_stage_a_support import OUT, load_rows, score_with_vectors, knn_scores, tfidf_scores  # noqa: E402
from retrain_models import live_stage_a  # noqa: E402

DATASET = ROOT / 'data/training/datasets/supervisory_relevance_auto_20261202_stage_a'
FIT_FROM = '2026-11-12'
MAX_EXTRA_PER_DAY = 8  # extra articles the reviewer reads a day, at most, on the fit days


def evaluate(y, keep, extra):
    rescued = extra & ~keep
    found = keep | rescued
    return {'missed_by_finbert': int(((~keep) & (y == 1)).sum()), 'recovered': int((rescued & (y == 1)).sum()),
            'missed_after': int(((~found) & (y == 1)).sum()), 'extra_to_review': int(rescued.sum()),
            'recall_after': round(float((found & (y == 1)).sum() / max(1, (y == 1).sum())), 4)}


def main() -> None:
    rows = load_rows(DATASET)
    model = live_stage_a()
    prob, vec = score_with_vectors(rows, model, OUT / f'cache_{Path(model).parent.name}_{DATASET.name}.npz')
    y = np.array([r['y'] for r in rows]); days = np.array([r['day'] for r in rows])
    texts = np.array([(r['headline'] + ' . ') * 2 + r['article_text'][:2000] for r in rows])
    test_days = sorted({r['day'] for r in rows if r['split'] == 'test'})
    fit = np.where((days >= FIT_FROM) & (days < test_days[0]))[0]; test = np.where(days >= test_days[0])[0]
    target = np.concatenate([fit, test]); nf = len(fit)
    knn = knn_scores(vec, y, days, target, 40); tf = tfidf_scores(texts, y, days, target)
    keep = prob[target] >= 0.5
    fit_days = len(set(days[fit])); test_days_n = len(test_days)
    rules = {}
    for name, score in (('k-NN', knn), ('TF-IDF', tf), ('k-NN or TF-IDF', None)):
        best = None
        grid = np.arange(0.30, 0.96, 0.025)
        for t in grid:
            for t2 in (grid if score is None else [None]):
                extra = (knn >= t) | (tf >= t2) if score is None else score >= t
                m = evaluate(y[fit], keep[:nf], extra[:nf])
                if m['extra_to_review'] > MAX_EXTRA_PER_DAY * fit_days:
                    continue
                key = (m['recovered'], -m['extra_to_review'])
                if best is None or key > best[0]:
                    best = (key, t, t2, extra)
        _, t, t2, extra = best
        rules[name] = {'threshold': round(float(t), 3), 'threshold_tfidf': None if t2 is None else round(float(t2), 3),
                       'fit': evaluate(y[fit], keep[:nf], extra[:nf]), 'test': evaluate(y[test], keep[nf:], extra[nf:])}
        rules[name]['test']['extra_per_day'] = round(rules[name]['test']['extra_to_review'] / test_days_n, 1)
    report = {'created': datetime.now().isoformat(timespec='seconds'), 'model': model, 'max_extra_per_day_on_fit_days': MAX_EXTRA_PER_DAY,
              'test_days': test_days, 'test_keep': int(y[test].sum()), 'rules': rules}
    path = OUT / f'rescue_{datetime.now():%Y%m%d_%H%M}.json'
    path.write_text(json.dumps(report, indent=1), encoding='utf-8')
    for name, r in rules.items():
        t = r['test']
        print(f"{name:16} thr {r['threshold']}{'' if r['threshold_tfidf'] is None else '/' + str(r['threshold_tfidf'])} | "
              f"FinBERT missed {t['missed_by_finbert']}, recovered {t['recovered']}, still missed {t['missed_after']} | "
              f"recall {t['recall_after']} | extra to review {t['extra_to_review']} ({t['extra_per_day']}/day)")
    print('report:', path.relative_to(ROOT))


if __name__ == '__main__':
    main()
