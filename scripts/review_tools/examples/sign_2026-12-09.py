"""Signed decisions for Wednesday 9 December 2026 (covers news after the 8 Dec send at 09:52 and 9 Dec).

Inclusive; Budget kept to the financial domain; repeats of the 26 Nov-8 Dec editions and
duplicates out; other papers' reports linked. CBSL's response to the Daily FT NDB story is new
(the system matched it to the 8 Dec NDB story). Tuesday's market close replaces the intraday quote;
Daily Mirror's "Indices close in red" is Monday's session, sent on 8 Dec.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-12-09/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SEYLAN = 'LOLC sells 9.9% Seylan Bank stake'
FRAUD4B = 'Another suspect arrested for aiding and abetting Rs. 4 billion'
SCAM = 'Woman arrested over USD 4,260 online investment scam'
CYBER = 'Cabinet clears seven new projects under Cybersecurity Strategy'
FOREX = 'Cabinet nod for new forex regulations'
ALPHA = 'Alpha Fire Services acquires Maxaire'
DITWAH = 'Only Rs. 87.6 b of Rs. 500 b Ditwah recovery'
FREEDOM = 'rises nine spots to 119th in 2026 Economic Freedom Report'

INCLUDE = {
    # CBSL & Bank Supervisory
    'CBSL responds: IMF reveals NDB': (K, 'CBSL says the Daily FT misread the IMF report on the NDB fraud (new statement; the system matched it to the 8 Dec story).', None),
    SEYLAN: (K, 'Ceylon Steel buys 9.99% of Seylan Bank from LOLC for Rs 2.75 b (bank ownership).', None),
    'Ceylon Steel Buys 9.99% Stake in Seylan Bank': (K, 'Same deal.', SEYLAN),
    'Ceylon Steel buys 9.99-pct stake in Seylan Bank': (K, 'Same deal.', SEYLAN),
    'Ceylon Steel Corporation acquires substantive stake in Seylan Bank': (K, 'Same deal.', SEYLAN),
    'Sampath Bank seeks shareholder approval for bond issue': (K, 'Sampath EGM on 7 Jan for a Basel III Tier 2 debenture issue.', None),
    FRAUD4B: (K, 'Another arrest in the Rs 4 b public investment fraud.', None),
    'Another suspect arrested in Rs. 4 Bn financial fraud': (K, 'Same arrest.', FRAUD4B),
    'Man arrested over alleged Rs. 4 Bn investment fraud': (K, 'Same arrest.', FRAUD4B),
    SCAM: (K, 'Online investment scam arrest.', None),
    'Woman arrested over US$ 4,260 online investment scam': (K, 'Same arrest.', SCAM),
    'Woman arrested over alleged USD 4,260 online investment fraud': (K, 'Same arrest.', SCAM),
    'Police freeze Rs. 8.6 million vehicle over suspected money laundering': (K, 'Money-laundering asset freeze.', None),
    "Further hearing in Wele Suda's money laundering case": (K, 'Money-laundering case hearing date.', None),
    # Banking sector developments
    'DFCC Bank named joint winner in Governance': (B, 'DFCC Bank governance award.', None),
    # Other financial
    'LB Finance PLC secures 1st place in K Seeds': (O, 'Finance company ranking (29 listed finance companies, Q2 results).', None),
    'Most Respected Life Insurer': (O, 'Insurer reputation ranking.', None),
    'New insurance scheme introduced for dried fish': (O, 'State agricultural insurer’s new weather cover for dried-fish producers.', None),
    # Markets and external
    'Foreigners dump Sri Lanka rupee bonds for seventh straight week': (M, 'Foreign selling of rupee bonds, seventh week.', None),
    'rupee closes at 333.05/10': (M, 'Tuesday rupee close and bond yields.', None),
    'stocks close down 0.41-pct': (M, 'Tuesday 8 Dec CSE close.', None),
    'Debt Office rejects T-bill bids': (M, 'Follow-up to the 30 Nov story with new figures: Rs 37 b raised at 10.9% through the 2 Dec tap, dealers supplied about Rs 40 b.', None),
    'targets US$36 billion in export revenue by 2030': (M, 'Export revenue target of $36 b by 2030.', None),
    FOREX: (M, 'New Foreign Exchange Act order on residents’ outward capital transactions, on CBSL’s recommendation.', None),
    'Sri Lanka to raise foreign exchange limits under new order': (M, 'Same order.', FOREX),
    ALPHA: (M, 'Listed Alpha Fire Services buys 99.55% of Maxaire for Rs 129 m.', None),
    'Alpha Fire Services buys Maxaire': (M, 'Same deal.', ALPHA),
    # Macro and fiscal
    DITWAH: (X, 'CoPF: Rs 87.6 b of the Rs 500 b cyclone allocation spent; Rs 260 b carried to 2027.', None),
    'CoPF approves Rs. 260 billion for post-Ditwah reconstruction': (X, 'Same CoPF meeting.', DITWAH),
    FREEDOM: (X, 'Economic Freedom of the World ranking: 119th of 165.', None),
    'climbs nine places to 119th in global economic freedom index': (X, 'Same report.', FREEDOM),
    'ranks 119th in 2026 Economic Freedom Report': (X, 'Same report.', FREEDOM),
    'Private investment to slide to 18.5% of GDP in 2027': (X, 'IMF staff report: private investment forecast cut to 18.5% of GDP in 2027.', None),
    'SriLankan Airlines may need outside experts': (X, 'IMF staff report on the SriLankan Airlines turnaround (state-owned enterprise).', None),
    'Ageing population poses major challenges for SL': (X, 'Deputy Finance Minister on ageing and growth (demographic context, as on 4 Nov).', None),
}
EXCLUDE = {
    # Repeats of sent editions and superseded figures
    'Union Bank choir spreads': 'Union Bank, SLID and ACCA Christmas concert for the Cancer Society, sent on 4 Dec.',
    'Indices close in red': 'Monday 7 Dec session (turnover Rs 923 m), sent on 8 Dec.',
    'rupee at 332.96/333.05': 'Tuesday intraday quote; the close (333.05/10) is used.',
    'tax revenue up 15-pct to Rs4,655bn': 'Jan-Oct tax revenue Rs 4,655 b, sent on 7 Dec.',
    'Budget deficit narrows to Rs 78.6 b': '10-month Budget deficit, sent on 8 Dec.',
    'capital spending lags at 38-pct': 'Same Fiscal Review (capital spending 38.1% of allocation), sent on 8 Dec.',
    'IMF praises Sri Lanka’s Aswesuma': 'IMF on Aswesuma, sent on 7 Dec (Selected Issues takeaways).',
    'AIA Insurance Lanka earns triple recognition': 'Sent on 26 Nov.',
    'MyCRIB App empowers': 'MyCRIB app launch, sent on 26 Nov.',
    'Commercial Bank and employees unite to rebuild cyclone-ravaged school': 'ComBank school rebuild, sent on 2 Dec.',
    'Tea sale average down': 'November tea average, left out on 7 Dec.',
    # Opinion, commentary and Budget commentary
    'Making housing finance truly inclusive': 'Budget commentary (opinion column).',
    'non-debt IMF program after EFF ends in March: A response': 'Reader’s letter responding to a Daily FT story.',
    'Budget 2027 marks shift': 'Post-Budget seminar remarks (Budget commentary).',
    'Weather shocks cost-of-living crisis': 'Opinion column.',
    'Settling the State': 'Editorial on the Rs 11 b arrears payment sent on 8 Dec.',
    'Building Resilient Food, Urban, and Energy Systems': 'Report of an October IPS roundtable.',
    'Wage jobs key to upper-middle income': 'UNICEF economist at a Philippines forum; not about Sri Lanka.',
    # Not the financial domain
    # Editor, 9 Dec 2026: cyber stories only with a bank, payment, fraud or financial-sector link.
    CYBER: 'Government cyber-security projects (Sri Lanka CERT); no bank, payment, fraud or financial-sector link. Editor, 9 Dec 2026.',
    'Cabinet approves seven new cybersecurity projects': 'Same decision; not the financial domain.',
    'Sri Lanka CERT to lead seven new cybersecurity projects': 'Same decision; not the financial domain.',
    'CERT launches 7 new cybersecurity projects': 'Same decision; not the financial domain.',
    'Cabinet approves 7 new projects to strengthen cyber security': 'Same decision; not the financial domain.',
    'e-ticketing': 'Tourist-site ticketing system (Cabinet decision).',
    'Centralized Electronic Ticketing': 'Tourist-site ticketing system (Cabinet decision).',
    'Aditya Birla Global Trading secures four-month crude': 'Crude oil supply.',
    'Vegetable prices soar': 'Food prices.',
    'Modernise Sri Lanka’s Digital Infrastructure': 'US digital-infrastructure aid.',
    'Ceylon Chamber drives MSME': 'Chamber MSME dialogue.',
    'raw cashew': 'Cashew imports.',
    'Rs. 26.5 bn grid investment': 'Energy Budget allocation outside the financial domain.',
}
rows, seen, lead_url = [], set(), {}
for r in queue + trace:
    if r['source_url'] in seen:
        continue
    # A publisher's second URL for the same article is dropped by the pipeline; never make it the lead.
    if str(r.get('decision_reason', '')).startswith('ALIAS_OF_PUBLISHER_ARTICLE'):
        continue
    h = r['headline'].casefold()
    for key, (section, note, same_as) in INCLUDE.items():
        if key.casefold() in h:
            row = {'source_url': r['source_url'], 'review_decision': 'INCLUDE', 'reviewer': REVIEWER, 'review_notes': note,
                   'editorial_section': section, 'headline': r['headline'], 'same_event_as': same_as or '', 'standalone': ''}
            if not same_as:
                if key in lead_url:
                    row['same_event_as'] = key
                else:
                    lead_url[key] = r['source_url']
            rows.append(row)
            seen.add(r['source_url'])
            break
    else:
        for key, note in EXCLUDE.items():
            if key.casefold() in h:
                rows.append({'source_url': r['source_url'], 'review_decision': 'EXCLUDE', 'reviewer': REVIEWER, 'review_notes': note,
                             'editorial_section': '', 'headline': r['headline'], 'same_event_as': '', 'standalone': ''})
                seen.add(r['source_url'])
                break
missing_leads = [k for k, v in INCLUDE.items() if v[2] and v[2] not in lead_url]
assert not missing_leads, missing_leads
for row in rows:
    if row['same_event_as']:
        row['same_event_as'] = lead_url[row['same_event_as']]
unresolved = [r['headline'] for r in queue if r['source_url'] not in seen]
assert not unresolved, unresolved
print('keys not found:', [k for k in list(INCLUDE) + list(EXCLUDE) if not any(k.casefold() in x['headline'].casefold() for x in rows)])
with (D / 'news_material_editorial_decisions.csv').open('w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['source_url', 'review_decision', 'reviewer', 'review_notes', 'editorial_section', 'headline', 'same_event_as', 'standalone', 'carry_forward_reason', 'prior_report'])
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'decisions;', sum(r['review_decision'] == 'INCLUDE' for r in rows), 'included;', sum(bool(r['same_event_as']) for r in rows), 'linked')

path = D / 'news_coverage_verified.json'
sheet = json.loads(path.read_text(encoding='utf-8-sig'))
ACCEPT = {
    'Daily News': {
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'Collected from the site-wide RSS feed (21 pages, pagination complete); nine items had no text.',
        'INVALID_ARTICLE_EXTRACTION': ('Nine empty feed items checked: two cartoons, a photo of the day, an untitled art-exhibition '
                                       'notice, a cricket item, a fishermen weather warning and the 7 Dec data notes (exchange '
                                       'rates, coconut prices, share-market statistics). No news article lost.'),
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of those nine items.',
    },
}
for publisher, accept in ACCEPT.items():
    entry = sheet['publishers'].get(publisher)
    if not entry or entry.get('status') == 'VERIFIED' or not entry.get('automatic_issues'):
        continue
    unknown = [i for i in entry['automatic_issues'] if i not in accept]
    assert not unknown, (publisher, unknown)
    entry.update(status='VERIFIED', reviewer=REVIEWER, reviewed_at=datetime.now().astimezone().isoformat(),
                 review_notes='Every automatic issue inspected and accepted with a reason.', accepted_issues={i: accept[i] for i in entry['automatic_issues']})
pending = [p for p, e in sheet['publishers'].items() if e.get('automatic_issues') and e.get('status') != 'VERIFIED']
assert not pending, pending
path.write_text(json.dumps(sheet, indent=2, ensure_ascii=False), encoding='utf-8')
print('coverage signed')
