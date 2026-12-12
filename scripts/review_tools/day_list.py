"""Every article of a day's run with its decision, for the editorial review.

    python scripts/review_tools/day_list.py 2026-11-19 > day.txt

Columns: decision | section | publisher | published | headline | model keep, ranker | reason.
Included first, then the review queue, already-sent and excluded.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

csv.field_size_limit(10 ** 8)
day = sys.argv[1]
D = Path(f'data/processed/reports/{day}/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
rows = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
print('REVISION', rev)
print(Counter(r['decision'] for r in rows))
order = {'INCLUDE': 0, 'REVIEW': 1, 'ALREADY_SENT': 2, 'EXCLUDE': 3}
for r in sorted(rows, key=lambda r: (order.get(r['decision'], 9), r['section'], r['source_name'])):
    print(r['decision'][:7], '|', r['section'][:4], '|', r['source_name'][:11], '|', r['publication_date'][5:], '|',
          r['headline'][:100], '|', r['model_operational_keep'][:1], r['ranker_score'][:4], '|', r['decision_reason'][:45])
