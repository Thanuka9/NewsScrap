"""Sinhala shadow labels for 8 and 9 December 2026 (Claude reviewing for thanuka).

Labels every article of the latest collection run of each shadow day: KEEP for the financial
domain the English brief covers (banking, CBSL and monetary data, markets and listed-company
deals, insurers and finance companies, fiscal figures, financial crime), NOISE for the rest.
The English editorial rules apply: Budget only when the headline is in the financial domain,
cyber only with a financial link, no weather, politics, crude oil, food prices or aid for
digital infrastructure. Same-story reports share an event_group. Run from the repository root.
"""
import csv
from pathlib import Path

REVIEWER = 'Claude (reviewing for thanuka)'
RUNS = Path('pilots/sinhala_news/runs')
DAYS = ['collection-20261208-124136-4549353e', 'collection-20261209-103021-b96ebe2c']
# id: (event_group, note, critical)
KEEP = {
    'www.lankadeepa.lk/701690': ('bank-credit-oct', 'Commercial banks: private-sector credit up Rs 128 b (CBSL data).', False),
    'www.lankadeepa.lk/701694': ('bank-credit-oct', 'Commercial banks: credit to government up Rs 29.1 b (CBSL data).', False),
    'biz.adaderana.lk/250436': ('reserves-nov', 'Official reserves $7.25 b in November.', False),
    'sinhala.adaderana.lk/255808': ('reserves-nov', 'Official reserves $7.25 b in November.', False),
    'biz.adaderana.lk/250429': ('cbsl-fx-purchases', 'CBSL dollar purchases and sales, 11 months.', False),
    'www.lankadeepa.lk/701693': ('cbsl-fx-purchases', 'CBSL bought $336 m in November (sent in English on 7 Dec).', False),
    'www.lankadeepa.lk/701770': ('imf-growth-2027', 'IMF staff report: 2027 growth forecast 3.9%.', False),
    'biz.adaderana.lk/250446': ('budget-deficit-oct', '10-month Budget deficit Rs 78.6 b.', False),
    'www.lankadeepa.lk/701686': ('lankem-rights', 'Lankem Developments Rs 2.9 b rights issue (listed company).', False),
    'www.lankadeepa.lk/701687': ('asiri-stake', 'Asiri group sells 17.98% of Asiri Surgical Hospitals (listed share deal).', False),
    'www.lankadeepa.lk/701767': ('insurers-gwp', 'Listed insurers gross written premium up 20%.', False),
    'www.lankadeepa.lk/701682': ('vallibel-finance', 'Vallibel Finance revenue up 54.8% (finance company results).', False),
    'www.lankadeepa.lk/701685': ('lankem-kotagala', 'Lankem to buy 51.43% of Kotagala Plantations for Rs 2.83 b (listed takeover).', False),
    'www.lankadeepa.lk/701692': ('hnb-lending-2027', 'HNB MD: banks will tighten lending criteria in 2027.', False),
    'biz.adaderana.lk/250457': ('hnb-general-fitch', 'Fitch upgrades HNB General Insurance to A+(lka).', False),
    'sinhala.adaderana.lk/255884': ('export-target', 'Government targets $36 b export revenue by 2030.', False),
    'biz.adaderana.lk/250455': ('cse-close', 'CSE falls below 21,000; Rs 5.5 b turnover.', False),
    'www.lankadeepa.lk/701643': ('inflation-outlook', 'Inflation back to 5% in the second half of next year.', False),
    'biz.adaderana.lk/250447': ('seylan-stake', 'Ceylon Steel (Lanwa) buys 9.99% of Seylan Bank (bank ownership).', True),
    'www.lankadeepa.lk/701696': ('cse-women-forum', 'CSE women-led business capital market forum.', False),
    'www.lankadeepa.lk/701740': ('unemployment-q2', 'Unemployment rate 4.0% in Q2 2026 (Finance Ministry report).', False),
    'sinhala.adaderana.lk/255861': ('ditwah-supplementary', 'CoPF approves Rs 260 b Ditwah supplementary estimate.', False),
    'www.lankadeepa.lk/701745': ('ditwah-supplementary', 'CoPF approves Ditwah supplementary estimate.', False),
    'biz.adaderana.lk/250433': ('janashakthi-finance-award', 'Janashakthi Finance HR award (finance company).', False),
    'www.lankadeepa.lk/701711': ('smib-95', 'State Mortgage and Investment Bank 95th anniversary stamp.', False),
    'www.lankadeepa.lk/701669': ('matara-coop-fraud', 'Matara multi-purpose co-op deposit fraud: Rs 221 crore gap, vehicles and land frozen, former MP held.', True),
    'sinhala.adaderana.lk/255882': ('wele-suda-ml', 'Wele Suda money-laundering case hearing date (as in the English 9 Dec brief).', False),
    'biz.adaderana.lk/250438': ('hnb-united-motors', 'HNB and United Motors leasing partnership.', False),
    'sinhala.adaderana.lk/255895': ('dried-fish-insurance', 'New insurance cover for dried-fish producers (as in the English 9 Dec brief).', False),
    'sinhala.adaderana.lk/255864': ('fraud-proceeds-car', 'Rs 8.6 m car bought with fraud proceeds frozen (money laundering, as in the English 9 Dec brief).', False),
    'biz.adaderana.lk/250449': ('janashakthi-life-marathon', 'Janashakthi Life half-marathon partnership (insurer).', False),
    # Corrected 11 Dec 2026: labelled NOISE at first, but the same story was KEEP on 10 Dec
    # (www.lankadeepa.lk/701826) and the English edition carried it on 2 Dec.
    'biz.adaderana.lk/250434': ('ceylinco-hall-of-fame', 'Ceylinco Life MD in the insurance institute Hall of Fame (English carried it on 2 Dec).', False),
}
NOISE_NOTES = {
    'sinhala.adaderana.lk/255859': 'Government cyber-security projects; no financial link (editor, 9 Dec 2026).',
}
NOISE_DEFAULT = 'Reviewed; outside the financial domain.'

for name in DAYS:
    path = RUNS / name / 'policy_review.csv'
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        fields = list(reader.fieldnames)
        rows = list(reader)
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
