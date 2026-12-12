"""Sinhala shadow labels for 10 December 2026 (Claude reviewing for thanuka).

Same rules as label_sinhala_2026-12-09.py: KEEP for the financial domain the English brief
covers, NOISE for the rest; same-story reports share an event_group (groups carried over from
8-9 Dec keep their names). Foreign stories with no Sri Lankan link, digital-infrastructure aid,
government cyber and digital-ID contracts, weather, politics and food prices stay out.
Run from the repository root.
"""
import csv
from pathlib import Path

REVIEWER = 'Claude (reviewing for thanuka)'
RUNS = Path('pilots/sinhala_news/runs')
DAYS = ['collection-20261210-103028-cf497c35']
# id: (event_group, note, critical)
KEEP = {
    'www.lankadeepa.lk/701836': ('revenue-oct', 'Government revenue Rs 5,027.4 b in Jan-Oct, up 16% (Finance Ministry review).', False),
    'www.lankadeepa.lk/701838': ('budget-deficit-oct', '10-month Budget deficit Rs 78.6 b (Sinhala carried it on 9 Dec).', False),
    'www.lankadeepa.lk/701839': ('senfin-money-supply', 'SenFin Research: M2b Rs 17.19 tr, up 11.1%; private credit drives inflation.', False),
    'biz.adaderana.lk/250462': ('adb-agri-loan', 'ADB $100 m agricultural value-chain finance loan.', False),
    'www.lankadeepa.lk/701837': ('seylan-stake', 'Ceylon Steel buys 9.99% of Seylan Bank (Sinhala carried it on 9 Dec).', True),
    'www.lankadeepa.lk/701829': ('insureme-h1', 'InsureMe Insurance Brokers H1 revenue up 38%, profit up 108%.', False),
    'biz.adaderana.lk/250457': ('hnb-general-fitch', 'Fitch upgrades HNB General Insurance (Sinhala carried it on 9 Dec).', False),
    'www.lankadeepa.lk/701834': ('alfa-fire-maxaire', 'Alfa Fire Services PLC buys 99.55% of Maxaire for Rs 129.4 m (listed company deal).', False),
    'biz.adaderana.lk/250464': ('combank-business-today', 'Commercial Bank first in Business Today Top Corporates.', False),
    'www.lankadeepa.lk/701827': ('peoples-euromoney', "People's Bank named Best Digital Bank (Euromoney 2026).", False),
    'sinhala.adaderana.lk/255959': ('supplementary-23b', 'CoPF approves Rs 23.4 b supplementary estimate (NSB, HDFC Bank) and Rs 4 b fertiliser estimate.', False),
    'www.lankadeepa.lk/701867': ('supplementary-23b', 'Same supplementary estimates.', False),
    'biz.adaderana.lk/250465': ('mastercard-growth-2027', 'Mastercard Economics Institute: 2027 growth 3.8%, inflation 6.3%.', False),
    'biz.adaderana.lk/250461': ('tourist-arrivals-dec', 'Tourist arrivals 2,132,313 for the year; 49,470 in the first six days of December.', False),
    'sinhala.adaderana.lk/255952': ('tourist-arrivals-dec', 'Same tourist arrivals data.', False),
    'sinhala.adaderana.lk/255927': ('tourist-arrivals-dec', 'Same tourist arrivals data.', False),
    'www.lankadeepa.lk/701864': ('microfinance-survey', 'Samurdhi survey of microfinance borrowers presented to a parliamentary subcommittee.', False),
    'www.lankadeepa.lk/701822': ('janashakthi-finance-award', 'Janashakthi Finance HR award (Sinhala carried it on 8 Dec).', False),
    'biz.adaderana.lk/250471': ('ceylinco-classroom', 'Ceylinco Life donates its 90th classroom (insurer; English carried it on 4 Dec).', False),
    'www.lankadeepa.lk/701826': ('ceylinco-hall-of-fame', 'Ceylinco Life MD in the insurance institute Hall of Fame (English carried it on 2 Dec).', False),
    'www.lankadeepa.lk/701824': ('hnb-sos', 'HNB invests Rs 3.2 m in SOS vocational training (bank).', False),
    'www.lankadeepa.lk/701825': ('combank-art', 'Commercial Bank children’s art competition (bank).', False),
    'biz.adaderana.lk/250475': ('hnb-cards-christmas', 'HNB card Christmas discounts up to 70% (English carried it on 8 Dec).', False),
    'sinhala.adaderana.lk/255954': ('crop-insurance-floods', 'Agricultural and Agrarian Insurance Board to pay for flood-damaged crops.', False),
    'sinhala.adaderana.lk/255895': ('dried-fish-insurance', 'New insurance cover for dried-fish producers (labelled on 9 Dec).', False),
}
NOISE_NOTES = {
    'sinhala.adaderana.lk/255949': 'US Federal Reserve decision; no Sri Lankan link (English left it out on 10 Dec).',
    'sinhala.adaderana.lk/255951': 'Foreign company pay; no Sri Lankan link.',
    'www.lankadeepa.lk/701794': 'US grant for digital transformation; aid for digital infrastructure stays out.',
    'biz.adaderana.lk/250463': 'US grant for digital transformation; aid for digital infrastructure stays out.',
    'sinhala.adaderana.lk/255937': 'US grant for digital transformation; aid for digital infrastructure stays out.',
    'biz.adaderana.lk/250474': 'Government digital-ID contract (Infosys); not the financial domain.',
    'sinhala.adaderana.lk/255936': 'Government digital-ID contract (Infosys); not the financial domain.',
    'www.lankadeepa.lk/701861': 'Government digital-ID contract (Infosys); not the financial domain.',
    'biz.adaderana.lk/250473': 'Government cyber-security centre; no financial link (editor, 9 Dec 2026).',
    'www.lankadeepa.lk/701819': 'Mobile cyber-security partnership; no financial link.',
    'www.lankadeepa.lk/701828': 'Long commentary on crisis recovery; opinion stays out.',
    'biz.adaderana.lk/250466': 'Tea trade (English left it out on 10 Dec).',
    'sinhala.adaderana.lk/255900': 'Food prices.',
    'sinhala.adaderana.lk/255904': 'Court case on misuse of state funds by a former minister; politics, not the financial sector.',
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
