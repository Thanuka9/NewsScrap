"""Sinhala shadow labels for 11 December 2026 (Claude reviewing for thanuka).

Same rules as label_sinhala_2026-12-10.py. The 10-11 Dec window repeats several 10 Dec stories;
they keep their KEEP label and event_group. Run from the repository root.
"""
import csv
from pathlib import Path

REVIEWER = 'Claude (reviewing for thanuka)'
RUNS = Path('pilots/sinhala_news/runs')
DAYS = ['collection-20261211-103035-b6ee3eb0']
# id: (event_group, note, critical)
KEEP = {
    'biz.adaderana.lk/250484': ('amana-takaful-stake', 'Janashakthi PLC buys 25.88% of Amana Takaful for Rs 2.2 b (insurer stake).', False),
    'biz.adaderana.lk/250478': ('rdb-lankaputhra', 'COPE: RDB made Rs 784 m extra provisions for Lankaputhra Development Bank bad loans.', True),
    'sinhala.adaderana.lk/255978': ('ev-tax-policy', 'Finance Ministry drafting a vehicle and EV tax policy after the IMF asked for the surcharge to go.', False),
    'biz.adaderana.lk/250483': ('ev-tax-policy', 'Same Ways and Means Committee session.', False),
    'biz.adaderana.lk/250477': ('visa-festive-payments', 'Visa advice on safe card and online payments for the festive season.', False),
    'www.lankadeepa.lk/701895': ('peoples-jpura-workshop', "People's Bank banking workshop for J'pura university students.", False),
    'www.lankadeepa.lk/701893': ('janashakthi-hall-of-fame', 'Janashakthi Life deputy chairman in the SLII Hall of Fame (insurer).', False),
    # Carried over from 9-10 Dec.
    'www.lankadeepa.lk/701894': ('hnb-general-fitch', 'Fitch upgrades HNB General Insurance (Sinhala carried it on 9 Dec).', False),
    'www.lankadeepa.lk/701897': ('combank-business-today', 'Commercial Bank first in Business Today Top Corporates (Sinhala carried it on 10 Dec).', False),
    'sinhala.adaderana.lk/255959': ('supplementary-23b', 'Rs 23.4 b supplementary estimate (Sinhala carried it on 10 Dec).', False),
    'www.lankadeepa.lk/701867': ('supplementary-23b', 'Same supplementary estimates.', False),
    'sinhala.adaderana.lk/255952': ('tourist-arrivals-dec', 'Tourist arrivals (Sinhala carried them on 10 Dec).', False),
    'www.lankadeepa.lk/701864': ('microfinance-survey', 'Microfinance borrower survey (Sinhala carried it on 10 Dec).', False),
    'sinhala.adaderana.lk/255954': ('crop-insurance-floods', 'Crop compensation for flood damage (Sinhala carried it on 10 Dec).', False),
    'www.lankadeepa.lk/701879': ('crop-insurance-floods', 'Same crop compensation.', False),
    'www.lankadeepa.lk/701896': ('hnb-cards-christmas', 'HNB card Christmas discounts (Sinhala carried them on 10 Dec).', False),
    'biz.adaderana.lk/250475': ('hnb-cards-christmas', 'HNB card Christmas discounts (Sinhala carried them on 10 Dec).', False),
}
NOISE_NOTES = {
    'sinhala.adaderana.lk/255949': 'US Federal Reserve decision; no Sri Lankan link (English left it out on 10 Dec).',
    'sinhala.adaderana.lk/255951': 'Foreign company pay; no Sri Lankan link.',
    'sinhala.adaderana.lk/256008': 'India-UAE trade target; no Sri Lankan link.',
    'www.lankadeepa.lk/701883': 'Government cyber-security centre; no financial link (editor, 9 Dec 2026).',
    'sinhala.adaderana.lk/255980': 'Government cyber-security centre; no financial link (editor, 9 Dec 2026).',
    'www.lankadeepa.lk/701898': 'Long commentary on human capital; opinion stays out.',
    'sinhala.adaderana.lk/255972': 'Arrest over a former political fund; politics, not the financial sector.',
    'sinhala.adaderana.lk/255984': 'Arrest over a former political fund; politics, not the financial sector.',
    'sinhala.adaderana.lk/255968': 'Bribery-commission corruption case; not the financial sector.',
    'sinhala.adaderana.lk/256009': 'Expressway issues at CoPF; not the financial domain.',
    'sinhala.adaderana.lk/255993': 'Budget committee votes on ministry heads; general Budget proceedings stay out.',
}
NOISE_DEFAULT = 'Reviewed; outside the financial domain.'

for name in DAYS:
    path = RUNS / name / 'policy_review.csv'
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        fields = list(reader.fieldnames)
        rows = list(reader)
    assert set(KEEP) <= {r['id'] for r in rows}, set(KEEP) - {r['id'] for r in rows}
    for row in rows:
        if row['id'] in KEEP:
            group, note, critical = KEEP[row['id']]
            row.update(label='KEEP', event_group=group, critical='yes' if critical else '', reviewer=REVIEWER, notes=note)
        else:
            row.update(label='NOISE', event_group='', critical='', reviewer=REVIEWER,
                       notes=NOISE_NOTES.get(row['id'], NOISE_DEFAULT))
    assert all(r['label'] for r in rows)
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(name, len(rows), 'labelled,', sum(r['label'] == 'KEEP' for r in rows), 'KEEP')
