"""Forward-in-time evaluation: each day is scored by a model trained only on earlier days."""
from __future__ import annotations

from collections import defaultdict

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

from . import model as models

PIPELINE_SCORE = {'INCLUDE': 0.9, 'REVIEW': 0.5}


def pipeline_proba(rows) -> np.ndarray:
    return np.array([PIPELINE_SCORE.get(r['pipeline_decision'], 0.05) for r in rows])


def rolling(rows, kind: str, first_test: int = 10, log=None):
    """Out-of-time probabilities for every day from the first_test-th onward."""
    days = sorted({r['day'] for r in rows})
    out_rows, out_p = [], []
    for i, day in enumerate(days[first_test:], start=first_test):
        train = [r for r in rows if r['day'] < day]
        test = [r for r in rows if r['day'] == day]
        if kind == 'pipeline':
            p = pipeline_proba(test)
        else:
            m = models.make(kind).fit(train, [r['label_include'] for r in train])
            p = m.predict_proba(test)
        out_rows.extend(test)
        out_p.extend(p)
        if log:
            log(f'{kind} {day} trained on {len(train)}')
    return out_rows, np.array(out_p)


def choose_thresholds(y, p, precision: float = 0.95, miss_rate: float = 0.02):
    """Auto-include above hi at the target precision; auto-exclude below lo, losing at most miss_rate of includes."""
    y, p = np.asarray(y), np.asarray(p)
    order = np.sort(np.unique(p))
    hi = 1.01
    for t in order:
        sel = p >= t
        if sel.sum() >= 5 and y[sel].mean() >= precision:
            hi = float(t)
            break
    positives = max(1, y.sum())
    lo = 0.0
    for t in order:
        if ((p < t) & (y == 1)).sum() / positives <= miss_rate:
            lo = float(t)
        else:
            break
    return lo, max(hi, lo)


def operating(rows, p, lo, hi):
    """Per-day counts at the three-way operating point."""
    per = defaultdict(lambda: defaultdict(int))
    for r, s in zip(rows, p):
        d = per[r['day']]
        y = r['label_include']
        d['includes'] += y
        if s >= hi:
            d['auto_include'] += 1
            d['wrong_include'] += 1 - y
            d['repeat_included'] += int(not y and r['pipeline_decision'] == 'ALREADY_SENT')
        elif s < lo:
            d['auto_exclude'] += 1
            d['missed'] += y
        else:
            d['unsure'] += 1
            d['unsure_includes'] += y
    return {day: dict(v) for day, v in sorted(per.items())}


def summary(rows, p):
    y = np.array([r['label_include'] for r in rows])
    return {'auc': round(float(roc_auc_score(y, p)), 4), 'ap': round(float(average_precision_score(y, p)), 4)}


def section_accuracy(rows, first_test: int = 10):
    days = sorted({r['day'] for r in rows})
    inc = [r for r in rows if r['label_include'] and r['final_section']]
    right = base = total = 0
    for day in days[first_test:]:
        train = [r for r in inc if r['day'] < day]
        test = [r for r in inc if r['day'] == day]
        if not test:
            continue
        m = models.SectionModel().fit(train, [r['final_section'] for r in train])
        pred = m.predict(test)
        right += sum(a == r['final_section'] for a, r in zip(pred, test))
        base += sum(r['pipeline_section'] == r['final_section'] for r in test)
        total += len(test)
    return {'stories': total, 'model_accuracy': round(right / total, 3), 'pipeline_accuracy': round(base / total, 3)}
