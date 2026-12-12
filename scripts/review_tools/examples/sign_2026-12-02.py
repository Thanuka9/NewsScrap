"""Signed decisions for Wednesday 2 December 2026 (covers 1 Dec after its 11:36 send, and 2 Dec).

Inclusive; Budget kept to the financial domain; repeats of the 30 Nov and 1 Dec editions and
duplicates out; other papers' reports linked.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-12-02/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT20, SENT25, SENT1 = 'sent on 20 Nov.', 'sent on 25 Nov.', 'sent on 1 Dec.'
BREACH = 'Softlogic Life reports data breach'
ADB = 'cabinet approves $100mn ADB loan'
FISCAL = 'President rules out Budget changes'
LEVY = 'Government to remove rice import levy'
EXCISE = 'Excise beats Rs. 245 b'
HOF = 'Asoka Sirisena inducted into SLII Hall of Fame'

INCLUDE = {
    # CBSL & Bank Supervisory
    BREACH: (K, 'Unauthorised access at Softlogic Life Insurance Lanka (subsidiary) may have exposed customer and financial data.', None),
    'Softlogic Life unit detects unauthorised': (K, 'Same breach.', BREACH),
    'Sri Lankan company reports data breach': (K, 'Same breach.', BREACH),
    'Suspected hacking at SLILL': (K, 'Same breach; banks on alert.', BREACH),
    # Banking sector developments
    'People’s Bank reviving businesses': (B, 'People’s Bank business revival support.', None),
    'Amana Bank signs MoU with Wayamba': (B, 'Amana Bank university partnership.', None),
    'Commercial Development appoints Prasanna Indrajith': (B, 'ComBank property subsidiary board appointment.', None),
    'ComBank rebuild school': (B, 'ComBank rebuilds a cyclone-damaged school.', None),
    # Other financial
    'CBC Finance opens 26th branch': (O, 'CBC Finance new branch (the system had matched it to UB Finance’s branch).', None),
    'LB Finance to raise Rs. 7 b via debentures': (O, 'LB Finance Rs 7 b debenture issue.', None),
    'Union Assurance first Life Insurer in Sri Lanka to enable Google Pay': (O, 'Insurer enables Google Pay for premiums.', None),
    'Ceylon Guardian Investment Trust appoints': (O, 'Investment trust board appointment.', None),
    HOF: (O, 'Ceylinco Life MD inducted into the insurance institute’s Hall of Fame.', None),
    # Markets and external
    'CSE ends in red for fourth straight session': (M, 'Tuesday 1 Dec CSE close.', None),
    'rupee closes at 332.85/95': (M, '1 Dec rupee close.', None),
    'Low market participation keeps trading activity subdued': (M, 'Bond market.', None),
    'November tourist arrivals hit record high': (M, 'November arrivals a record 220,539 (new: the full month; the 22-day figure was sent on 1 Dec).', None),
    # Macro
    ADB: (X, 'Cabinet approves a $100 m ADB loan and $2.5 m grant for agricultural value chains.', None),
    'Cabinet clears over $ 100 m ADB funding for agri': (X, 'Same ADB loan.', ADB),
    'ADB to provide US$100 million facility': (X, 'Same ADB loan.', ADB),
    'Implementation of the Agricultural Value Chain Financing': (X, 'Same ADB loan.', ADB),
    FISCAL: (X, 'President rules out Budget changes; Rs 3.8 t borrowing in 2027; debt service Rs 4.85 t.', None),
    'No Room for Borrowed Money to Fund Salary': (X, 'Same remarks.', FISCAL),
    'President stands firm on 2027 budget': (X, 'Same remarks.', FISCAL),
    LEVY: (X, 'Rice import levy removed, sugar levy raised.', None),
    'Cabinet approves Parliament submission of rice, chili tax cuts': (X, 'Same tax changes.', LEVY),
    EXCISE: (X, 'Excise revenue beats the Rs 245 b 2026 target.', None),
    'Excise Department Makes History': (X, 'Same excise revenue.', EXCISE),
    'Two years, one vision': (X, 'PDMO on two years of public debt management reform.', None),
}
EXCLUDE = {
    'stocks close down 0.13-pct': 'Same Tuesday session; its S&P SL20 figure (+0.38%, 6,013) differs from CSE data (+0.22%, 6,003); Daily FT used.',
    'Indices close in red': 'Monday 30 Nov session, ' + SENT1,
    'trade deficit trims in October': 'October external sector release ' + SENT1,
    'Fuel import costs rise month-on-month': 'October external sector release ' + SENT1,
    'HNB General Insurance upgraded': 'Fitch insurer upgrades ' + SENT20,
    'Abans Finance records strong financial growth': 'Abans Finance results ' + SENT1,
    'WindForce to raise Rs5.4bn': 'WindForce rights issue ' + SENT1,
    'defaulted payment of EPF': 'EPF arrears ' + SENT1,
    'IMF Board To Take Up Sri Lanka': 'IMF Board date sent on 23 and 25 Nov; the outcome will follow.',
    'IMF arrangement ends in four months': 'Political remarks.',
    'fresh IMF facility inevitable': 'Commentary.',
    'Debt ratio decline will enable repayment': 'Remarks at an expressway opening.',
    'All-weather money machine': 'Opinion column.',
    'Inflation, growth and Central Bank independence': 'Opinion column (left out on 30 Nov too).',
    'Central Finance and Nations Trust Bank should merge': 'Opinion column.',
    'Odious Debt': 'Opinion.',
    'Tax compliance through simplification': 'Opinion.',
    'Alternatives to Budget': 'Budget commentary.',
    'Underused ISFTA': 'Trade commentary.',
    'Hayleys backs Expo 2027': 'Trade promotion; not financial.',
    'Colombo Port gains on UNCTAD': 'Port index; not financial.',
    'Ceylinco Life cuts carbon emissions': 'Environmental report; not financial.',
}
rows, seen, lead_url = [], set(), {}
for r in queue + trace:
    if r['source_url'] in seen:
        continue
    # A publisher's second URL for the same article is dropped by the pipeline; never make it the lead
    # (CRIB, 23 Nov 2026: the alias was signed as lead and the story fell out).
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
print('keys not found:', [k for k in INCLUDE if not any(k.casefold() in x['headline'].casefold() for x in rows)])
with (D / 'news_material_editorial_decisions.csv').open('w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['source_url', 'review_decision', 'reviewer', 'review_notes', 'editorial_section', 'headline', 'same_event_as', 'standalone', 'carry_forward_reason', 'prior_report'])
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'decisions;', sum(r['review_decision'] == 'INCLUDE' for r in rows), 'included;', sum(bool(r['same_event_as']) for r in rows), 'linked')

path = D / 'news_coverage_verified.json'
sheet = json.loads(path.read_text(encoding='utf-8-sig'))
ACCEPT = {
    'Daily News': {
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'Website behind a Cloudflare check; collected from the site-wide RSS feed, read to the window start.',
        'INVALID_ARTICLE_EXTRACTION': ('Short feed items checked by hand: cartoons, obituaries, a sermon notice, a magazine launch, a railway '
                                       'bridge, a foreign wire, a business award, and data notes (exchange rates, coconut prices, CSE statistics, '
                                       'Colombo inflation, construction PMI) whose news is covered by other papers or was sent on 1 Dec.'),
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of those short items.',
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
