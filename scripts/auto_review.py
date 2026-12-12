"""Shadow auto-reviewer (English). It never changes or sends an edition.

  evaluate               compare candidate models forward in time
  train [--kind K]       fit on every reviewed day and save the model
  shadow --date D        decide the morning edition of D beside the real review
  report [--date D]      score shadow days whose review is signed (default: all pending)
  readiness              is the shadow ready to replace the manual review?
  daily --date D         the scheduled step: shadow D, then score every signed shadow day
  sinhala-status         Sinhala labels so far and whether a model can be trained
  sinhala-train          fit the Sinhala model on the editor's labels (needs enough labels)
  sinhala-shadow --date D  score the Sinhala pilot's collection for D
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src')]
os.chdir(ROOT)
os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING', '1')

from bank_intel.auto_review import context, dataset, evaluate, shadow, sinhala  # noqa: E402

CANDIDATES = ('pipeline', 'text', 'embed:bge-small', 'embed:finbert', 'embed:bge-base',
              'blend:bge-small', 'blend:finbert', 'blend:bge-base')


def cmd_evaluate(args):
    rows = context.add_context(dataset.build())
    days = sorted({r['day'] for r in rows})
    first = max(5, len(days) - args.test_days)
    results = {}
    predictions = {}
    for kind in args.kinds or CANDIDATES:
        test_rows, p = evaluate.rolling(rows, kind, first_test=first)
        predictions[kind] = p
        y = [r['label_include'] for r in test_rows]
        import numpy as np
        half = sorted({r['day'] for r in test_rows})[len({r['day'] for r in test_rows}) // 2]
        cal = np.array([r['day'] < half for r in test_rows])
        t = shadow.include_threshold(np.array(y)[cal], p[cal])
        later = [r for r, c in zip(test_rows, cal) if not c]
        results[kind] = {**evaluate.summary(test_rows, p), 'threshold_from_first_half': t,
                         **shadow.binary_counts(later, p[~cal], t)}
        print(kind, json.dumps(results[kind]), flush=True)
    results['sections'] = evaluate.section_accuracy(rows, first_test=first)
    print('sections', json.dumps(results['sections']))
    out = ROOT / 'data/review/auto_review/model_selection.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'test_days': days[first:], 'results': results}, indent=2), encoding='utf-8')
    import csv
    with (out.parent / 'model_selection_predictions.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['day', 'source_url', 'headline', 'pipeline_decision', 'label_include', *predictions])
        for i, r in enumerate(test_rows):
            writer.writerow([r['day'], r['source_url'], r['headline'], r['pipeline_decision'], r['label_include'],
                             *(round(float(v[i]), 4) for v in predictions.values())])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    e = sub.add_parser('evaluate')
    e.add_argument('--kinds', nargs='*')
    e.add_argument('--test-days', type=int, default=12)
    t = sub.add_parser('train')
    t.add_argument('--kind', default=shadow.DEFAULT_KIND)
    s = sub.add_parser('shadow')
    s.add_argument('--date', required=True)
    r = sub.add_parser('report')
    r.add_argument('--date')
    sub.add_parser('readiness')
    d = sub.add_parser('daily')
    d.add_argument('--date', required=True)
    sub.add_parser('sinhala-status')
    sub.add_parser('sinhala-train')
    ss = sub.add_parser('sinhala-shadow')
    ss.add_argument('--date', required=True)
    args = parser.parse_args()

    if args.command == 'evaluate':
        cmd_evaluate(args)
    elif args.command == 'train':
        print(json.dumps(shadow.train(args.kind), indent=2))
    elif args.command == 'shadow':
        print(f'Shadow decisions: {shadow.shadow(args.date)}')
    elif args.command == 'report':
        for day in [args.date] if args.date else shadow.pending_reports():
            result = shadow.report(day)
            print(day, json.dumps(result['counts']) if result else 'not reviewed yet')
        print(json.dumps(shadow.readiness()))
    elif args.command == 'daily':
        # Shadow only: a failure here is logged and never affects the edition.
        if not shadow.MODEL_FILE.exists():
            print('No shadow model yet; run: auto_review.py train')
            return
        try:
            print(f'Shadow decisions: {shadow.shadow(args.date)}')
        except Exception as exc:  # noqa: BLE001
            print(f'Shadow run failed for {args.date}: {exc!r}')
        for day in shadow.pending_reports():
            try:
                result = shadow.report(day)
                print(day, json.dumps(result['counts']) if result else 'not reviewed yet')
            except Exception as exc:  # noqa: BLE001
                print(f'Shadow report failed for {day}: {exc!r}')
        print(json.dumps(shadow.readiness()))
    elif args.command == 'sinhala-status':
        print(json.dumps(sinhala.status(), indent=2))
    elif args.command == 'sinhala-train':
        print(json.dumps(sinhala.train(), indent=2))
    elif args.command == 'sinhala-shadow':
        print(f'Sinhala shadow decisions: {sinhala.shadow(args.date)}')
    elif args.command == 'readiness':
        print(json.dumps(shadow.readiness(), indent=2))


if __name__ == '__main__':
    main()
