"""Apply the operator's two additional inclusions to the existing signed review.

Run after the panel build has finished, then resume the governed release.
Preserves every other editorial and coverage decision.
"""
import csv
import json
from pathlib import Path

csv.field_size_limit(10 ** 8)
D = Path('data/processed/reports/2026-11-25/window_1d')
ADDITIONS = {
    'lawmaker questions central bank rate, SRR hike': (
        'KEY_BANKING_SUPERVISORY',
        'Operator requested inclusion: parliamentary scrutiny of CBSL rate and SRR '
        'decisions, state debt costs and SME financing; a distinct follow-up, not '
        'a repeat of the rate announcement or the SRR cost analysis.',
    ),
    'debt office on liability management, sovereign credit ratings': (
        'MACRO_SYSTEMIC_CONTEXT',
        'Operator requested inclusion: ADB training for the Public Debt Management '
        'Office on liability management, investor relations and sovereign ratings.',
    ),
}


def main():
    if (Path('data/runtime') / 'pipeline_owner.json').exists():
        raise SystemExit('Wait for the active pipeline to release its lock before editing decisions.')
    path = D / 'news_material_editorial_decisions.csv'
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        rows = list(reader)
    revision = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
    with (revision / 'article_decision_trace.csv').open(encoding='utf-8-sig', newline='') as stream:
        trace = list(csv.DictReader(stream))
    backup = path.with_suffix('.before_requested_additions.csv')
    if not backup.exists():
        backup.write_bytes(path.read_bytes())
    for key, (section, note) in ADDITIONS.items():
        matches = [r for r in trace if key.casefold() in r['headline'].casefold()]
        urls = {r['source_url'] for r in matches}
        assert len(urls) == 1, (key, urls)
        article = matches[0]
        existing = [r for r in rows if r['source_url'] == article['source_url']]
        assert len(existing) <= 1
        row = existing[0] if existing else {field: '' for field in fields}
        row.update(source_url=article['source_url'], headline=article['headline'],
                   review_decision='INCLUDE', reviewer='Codex (operator requested inclusion)',
                   review_notes=note, editorial_section=section, same_event_as='', standalone='')
        if not existing:
            rows.append(row)
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print('Applied both requested inclusions; all other decisions preserved.')


if __name__ == '__main__':
    main()
