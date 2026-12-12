"""Train the shadow reviewer, run it on a morning edition, and score it against the signed review.

The shadow never changes the edition. It writes its own decisions beside the day's files so they
can be compared with what the editor signed, and keeps a running agreement history that decides
when it is ready to take over.
"""
from __future__ import annotations

import csv
from datetime import datetime
import json
from pathlib import Path
import pickle

import numpy as np

from . import context, dataset, evaluate, model as models

ROOT_DIR = Path('data/processed/auto_review')
MODEL_FILE = ROOT_DIR / 'model.pkl'
META_FILE = ROOT_DIR / 'model.json'
HISTORY = Path('data/review/auto_review/history.csv')
DEFAULT_KIND = 'embed:bge-small'
# Readiness: over the last READY_DAYS shadow days, on average.
READY_DAYS = 10
READY_MAX_MISSED = 1.0
READY_MAX_WRONG = 3.0
HISTORY_FIELDS = ('day', 'articles', 'editor_includes', 'shadow_includes', 'agreed_includes', 'missed',
                  'wrong_include', 'repeat_included', 'unsure', 'section_agreed', 'section_checked')


def day_dir(day: str) -> Path:
    return dataset.REPORTS / day / 'window_1d'


def out_dir(day: str) -> Path:
    return day_dir(day) / 'auto_review'


def train(kind: str = DEFAULT_KIND, log=print) -> dict:
    rows = context.add_context(dataset.build())
    days = sorted({r['day'] for r in rows})
    log(f'{len(rows)} articles from {len(days)} reviewed days ({days[0]} to {days[-1]})')
    # Thresholds from forward-in-time scores, so they reflect unseen days.
    first = max(5, len(days) - 12)
    test_rows, p = evaluate.rolling(rows, kind, first_test=first, log=log)
    y = np.array([r['label_include'] for r in test_rows])
    t = include_threshold(y, p)
    lo, hi = evaluate.choose_thresholds(y, p, precision=0.95, miss_rate=0.02)
    clf = models.make(kind).fit(rows, [r['label_include'] for r in rows])
    included = [r for r in rows if r['label_include'] and r['final_section']]
    sections = models.SectionModel().fit(included, [r['final_section'] for r in included])
    ROOT_DIR.mkdir(parents=True, exist_ok=True)
    with MODEL_FILE.open('wb') as stream:
        pickle.dump({'kind': kind, 'include': clf, 'section': sections}, stream)
    meta = {'kind': kind, 'trained_at': datetime.now().isoformat(timespec='seconds'),
            'days': [days[0], days[-1]], 'day_count': len(days), 'articles': len(rows),
            'threshold': t, 'confident_exclude_below': lo, 'confident_include_from': hi,
            'forward_eval': {**evaluate.summary(test_rows, p), 'days': len({r['day'] for r in test_rows}),
                             **binary_counts(test_rows, p, t)}}
    META_FILE.write_text(json.dumps(meta, indent=2), encoding='utf-8')
    return meta


MISS_COST = 2.0


def include_threshold(y, p) -> float:
    """The threshold with the lowest cost on forward-in-time scores.

    The editor reviews inclusively: a missed story costs MISS_COST wrong inclusions.
    """
    best = (float('inf'), 0.5)
    y, p = np.asarray(y), np.asarray(p)
    for t in np.linspace(0.02, 0.98, 97):
        pred = p >= t
        cost = MISS_COST * (~pred & (y == 1)).sum() + (pred & (y == 0)).sum()
        if cost < best[0]:
            best = (float(cost), float(t))
    return round(best[1], 3)


def binary_counts(rows, p, t) -> dict:
    n = len({r['day'] for r in rows}) or 1
    y = np.array([r['label_include'] for r in rows])
    pred = np.asarray(p) >= t
    return {'missed_per_day': round(float((~pred & (y == 1)).sum()) / n, 2),
            'wrong_include_per_day': round(float((pred & (y == 0)).sum()) / n, 2),
            'editor_includes_per_day': round(float(y.sum()) / n, 2)}


def load():
    with MODEL_FILE.open('rb') as stream:
        bundle = pickle.load(stream)
    bundle['meta'] = json.loads(META_FILE.read_text(encoding='utf-8'))
    return bundle


def shadow(day: str) -> Path:
    """Decide every article of the morning edition and write auto_review_decisions.csv."""
    bundle = load()
    meta = bundle['meta']
    rows = dataset.morning_rows(day_dir(day))
    history = [r for r in dataset.build() if r['day'] < day]
    context.add_context(rows, history)
    p = bundle['include'].predict_proba(rows)
    sections = bundle['section'].predict(rows)
    target = out_dir(day)
    target.mkdir(parents=True, exist_ok=True)
    path = target / 'auto_review_decisions.csv'
    fields = ('source_url', 'review_decision', 'editorial_section', 'headline', 'source_name', 'confidence',
              'certainty', 'pipeline_decision', 'pipeline_reason', 'pipeline_section')
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for r, s, sec in sorted(zip(rows, p, sections), key=lambda x: -x[1]):
            include = s >= meta['threshold']
            certain = s >= meta['confident_include_from'] or s < meta['confident_exclude_below']
            writer.writerow({'source_url': r['source_url'], 'review_decision': 'INCLUDE' if include else 'EXCLUDE',
                             'editorial_section': sec if include else '', 'headline': r['headline'],
                             'source_name': r['source_name'], 'confidence': round(float(s), 4),
                             'certainty': 'CONFIDENT' if certain else 'UNSURE',
                             'pipeline_decision': r['pipeline_decision'], 'pipeline_reason': r['pipeline_reason'],
                             'pipeline_section': r['pipeline_section']})
    (target / 'auto_review_run.json').write_text(json.dumps(
        {'day': day, 'ran_at': datetime.now().isoformat(timespec='seconds'), 'model': meta,
         'articles': len(rows), 'includes': int((p >= meta['threshold']).sum())}, indent=2), encoding='utf-8')
    return path


def read_shadow(day: str) -> dict[str, dict]:
    path = out_dir(day) / 'auto_review_decisions.csv'
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return {dataset.url_key(r['source_url']): r for r in csv.DictReader(stream)}


def report(day: str) -> dict | None:
    """Compare the shadow with the editor's final decisions; None until the day is reviewed."""
    if not (out_dir(day) / 'auto_review_decisions.csv').exists():
        return None
    final = dataset.labelled_day(day_dir(day))
    if not final:
        return None
    shadow_rows = read_shadow(day)
    missed, wrong, agreed = [], [], []
    counts = dict.fromkeys(HISTORY_FIELDS, 0)
    counts['day'] = day
    for r in final:
        s = shadow_rows.get(dataset.url_key(r['source_url']))
        if s is None:
            continue
        counts['articles'] += 1
        shadow_in = s['review_decision'] == 'INCLUDE'
        counts['editor_includes'] += r['label_include']
        counts['shadow_includes'] += int(shadow_in)
        counts['unsure'] += int(s['certainty'] == 'UNSURE')
        item = {'headline': r['headline'], 'source': r['source_name'], 'confidence': s['confidence'],
                'pipeline': f"{r['pipeline_decision']}:{r['pipeline_reason']}"}
        if r['label_include'] and shadow_in:
            agreed.append(item)
            counts['section_checked'] += 1
            counts['section_agreed'] += int(s['editorial_section'] == r['final_section'])
        elif r['label_include']:
            missed.append(item)
        elif shadow_in:
            wrong.append(item)
            counts['repeat_included'] += int(r['pipeline_decision'] == 'ALREADY_SENT')
    counts.update(agreed_includes=len(agreed), missed=len(missed), wrong_include=len(wrong))
    result = {'counts': counts, 'missed': missed, 'wrong_include': wrong}
    (out_dir(day) / 'auto_review_agreement.json').write_text(json.dumps(result, indent=2, ensure_ascii=False),
                                                             encoding='utf-8')
    append_history(counts)
    return result


def append_history(counts: dict) -> None:
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    if HISTORY.exists():
        with HISTORY.open(encoding='utf-8', newline='') as stream:
            rows = [r for r in csv.DictReader(stream) if r['day'] != counts['day']]
    rows.append({k: counts[k] for k in HISTORY_FIELDS})
    rows.sort(key=lambda r: r['day'])
    with HISTORY.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=HISTORY_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def pending_reports() -> list[str]:
    """Shadow days whose review is now signed but not yet scored."""
    days = []
    for folder in sorted(dataset.REPORTS.glob('20??-??-??/window_1d/auto_review')):
        if (folder / 'auto_review_decisions.csv').exists() and not (folder / 'auto_review_agreement.json').exists():
            days.append(folder.parent.parent.name)
    return days


def readiness() -> dict:
    if not HISTORY.exists():
        return {'ready': False, 'reason': 'no shadow days scored yet', 'days': 0}
    with HISTORY.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))[-READY_DAYS:]
    n = len(rows)
    missed = sum(int(r['missed']) for r in rows) / max(1, n)
    wrong = sum(int(r['wrong_include']) for r in rows) / max(1, n)
    repeats = sum(int(r['repeat_included']) for r in rows)
    checked = sum(int(r['section_checked']) for r in rows)
    section = sum(int(r['section_agreed']) for r in rows) / max(1, checked)
    ready = n >= READY_DAYS and missed <= READY_MAX_MISSED and wrong <= READY_MAX_WRONG and repeats == 0
    return {'ready': ready, 'days': n, 'missed_per_day': round(missed, 2), 'wrong_include_per_day': round(wrong, 2),
            'repeats_included': repeats, 'section_agreement': round(section, 3),
            'bar': {'days': READY_DAYS, 'missed_per_day': READY_MAX_MISSED, 'wrong_include_per_day': READY_MAX_WRONG,
                    'repeats_included': 0}}
