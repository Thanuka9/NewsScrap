"""Pick the best Stage A model and KEEP cut-off on edition days no candidate trained on.

    python scripts/select_stage_a_model.py --calibration 2026-11-17,2026-11-18 --test 2026-11-19,2026-11-20,2026-11-23

Every candidate (the live model and each auto retrain with a saved best model) is scored once.
The KEEP cut-off is chosen on the calibration days and judged only on the test days, so the
tuning cannot flatter the result. Averaging the live model with a retrained one is tried too.
The chosen setting must find at least as many of the editor's stories as the live model.
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
csv.field_size_limit(10 ** 8)
OUT = ROOT / 'data/review/model_selection'
CUTS = [round(0.20 + 0.025 * i, 3) for i in range(25)]  # 0.20 .. 0.80


def candidates() -> list[str]:
    from retrain_models import live_stage_a
    found = [live_stage_a()]
    for folder in sorted((ROOT / 'data/processed/relevance_two_stage').glob('supervisory_relevance_auto_*_stage_a')):
        if (folder / 'best_model/model.safetensors').is_file():
            found.append(str((folder / 'best_model').relative_to(ROOT)).replace('\\', '/'))
    return list(dict.fromkeys(found))


def keep_probability(prediction: dict) -> float:
    confidence = float(prediction['confidence'] or 0)
    return confidence if prediction['predicted'] == 'KEEP' else 1 - confidence


def metrics(truth: list[str], prob: list[float], cut: float) -> dict:
    tp = sum(t == 'KEEP' and p >= cut for t, p in zip(truth, prob)); fp = sum(t != 'KEEP' and p >= cut for t, p in zip(truth, prob))
    fn = sum(t == 'KEEP' and p < cut for t, p in zip(truth, prob))
    precision = tp / (tp + fp) if tp + fp else 0.0; recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {'cut': cut, 'keep_recall': round(recall, 4), 'keep_precision': round(precision, 4), 'keep_f1': round(f1, 4),
            'kept': tp + fp, 'missed': fn}


def best_cut(truth: list[str], prob: list[float], min_recall: float) -> float:
    """Highest F1 on calibration among cut-offs that keep recall at least `min_recall`."""
    rows = [metrics(truth, prob, c) for c in CUTS]
    allowed = [r for r in rows if r['keep_recall'] >= min_recall] or rows
    return max(allowed, key=lambda r: (r['keep_f1'], -r['cut']))['cut']


def recommend(results: list[dict], live: str) -> str:
    """The deployable model (as deployed, 50% cut-off) that finds at least as many of the editor's
    stories as the live model with a better F1; the live model when none does."""
    live_result = next(r for r in results if r['model'] == live)['default']
    deployable = [r for r in results if not r['model'].startswith('average(') and r['model'] != live
                  and r['default']['keep_recall'] >= live_result['keep_recall'] and r['default']['keep_f1'] > live_result['keep_f1']]
    return max(deployable, key=lambda r: r['default']['keep_f1'])['model'] if deployable else live


def select(calibration: set[str], test: set[str], newest: int = 4, log=print) -> dict:
    """Score the live model and the `newest` saved retrains on unseen days; recommend a deployable one.

    The recommendation uses each model as deployed (the default 50% cut-off): it must find at
    least as many of the editor's stories as the live model and score a better F1. Tuned cut-offs
    and averages with the live model are reported for information only.
    """
    from build_editorial_stage_a_dataset import build
    from compare_stage_a_on_editorial_test import score
    stamp = datetime.now().strftime('%Y%m%d_%H%M')
    dataset = ROOT / 'data/training/datasets' / f'stage_a_selection_{stamp}'
    build(Path.home() / 'Downloads', dataset, set(), calibration, test, 2.5, 42, 0.0, ai_rows=False)
    rows = {}
    for split in ('validation', 'test'):
        with (dataset / f'{split}.csv').open(encoding='utf-8-sig') as stream:
            rows[split] = list(csv.DictReader(stream))
    truth = {s: [r['target_relevance_label'] for r in rows[s]] for s in rows}
    models = candidates()
    models = models[:1] + models[1:][-newest:]
    probs = {}
    for model in models:
        log(f'scoring {model}')
        scored = score(model, rows['validation'] + rows['test'])['predictions']
        n = len(rows['validation'])
        probs[model] = {'validation': [keep_probability(x) for x in scored[:n]], 'test': [keep_probability(x) for x in scored[n:]]}
    live = models[0]
    for model in models[1:]:
        probs[f'average(live, {model})'] = {s: [(x + y) / 2 for x, y in zip(probs[live][s], probs[model][s])] for s in ('validation', 'test')}
    live_cal_recall = metrics(truth['validation'], probs[live]['validation'], 0.5)['keep_recall']
    report = {'calibration_days': sorted(calibration), 'test_days': sorted(test), 'dataset': str(dataset.relative_to(ROOT)),
              'test_rows': len(rows['test']), 'test_keep': truth['test'].count('KEEP'), 'live': live, 'results': []}
    for name, pr in probs.items():
        cut = best_cut(truth['validation'], pr['validation'], live_cal_recall)
        report['results'].append({'model': name, 'default': metrics(truth['test'], pr['test'], 0.5),
                                  'tuned': metrics(truth['test'], pr['test'], cut)})
    report['recommended'] = recommend(report['results'], live)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{stamp}.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
    log(f"Test days {report['test_days']}: {report['test_rows']} articles, {report['test_keep']} kept by the editor")
    for r in sorted(report['results'], key=lambda r: -r['default']['keep_f1']):
        d, t = r['default'], r['tuned']
        log(f"{r['model'][-60:]:60} | default R {d['keep_recall']:.3f} P {d['keep_precision']:.3f} F1 {d['keep_f1']:.3f} missed {d['missed']}"
            f" | cut {t['cut']:.3f} R {t['keep_recall']:.3f} P {t['keep_precision']:.3f} F1 {t['keep_f1']:.3f}")
    log('RECOMMENDED: ' + report['recommended'])
    return report


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--calibration', required=True)
    p.add_argument('--test', required=True)
    p.add_argument('--newest', type=int, default=4, help='how many of the most recent retrains to compare with the live model')
    a = p.parse_args()
    from keep_awake import stay_awake
    stay_awake(True)  # an hour of CPU scoring; a locked screen is fine
    select(set(a.calibration.split(',')), set(a.test.split(',')), a.newest, log=lambda m: print(m, flush=True))


if __name__ == '__main__':
    main()
