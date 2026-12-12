"""Signed decisions for Thursday 26 November 2026 (covers 25 Nov after its send, and 26 Nov).

Inclusive; Budget kept to the financial domain (forums, reactions and commentary out);
repeats of the 25 Nov edition and duplicates out; other papers' reports linked.
No publisher coverage issues were raised today.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-11-26/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT25 = 'sent on 25 Nov.'
EXPORTS = 'Exports hit record $ 15.28 b'
TARIFFS = 'spared as US targets'
CSE = 'CSE rebounds, ends up 0.35%'
LAND = 'presses for faster land release'

INCLUDE = {
    # CBSL & Bank Supervisory (NBFI ratings go here)
    'Micro-Commerce secures BBB+': (K, 'People’s Micro-Commerce rated BBB+, the highest in the microfinance sector.', None),
    # Banking sector developments
    'Banks price credit risk': (B, 'Banks tighten credit terms and pricing as policy rates rise.', None),
    # Other financial
    'Insurance delivers strong Q3': (O, 'People’s Insurance Q3: PAT up 66%, GWP up 29% (new results; the 20 Nov item was its Fitch rating).', None),
    'Fintrex Finance grows': (O, 'Finance company first-half profit up 54% to Rs 442 m.', None),
    'First Capital Treasuries returns to profitability': (O, 'Primary dealer back to profit in 2Q (Rs 204 m PAT).', None),
    'Softlogic Finance appoints CEO': (O, 'Finance company board appointment.', None),
    'CRIB launches MyCRIB App': (O, 'Credit bureau launches a consumer app for credit reports.', None),
    'microfinance sector opens doors': (O, 'Microfinance network invites foreign investors under the new law.', None),
    'Allianz reaches highest-ever brand value': (O, 'Insurer brand ranking (kept to stay inclusive).', None),
    'Suwa Husma': (O, 'People’s Leasing health campaign.', None),
    'Union Assurance Suwamaga': (O, 'Insurer community programme.', None),
    'AIA Sri Lanka earns triple recognition': (O, 'Insurer awards.', None),
    # Markets and external
    CSE: (M, 'Tuesday 25 Nov CSE session.', None),
    'Easing oil prices': (M, 'Same 25 Nov session.', CSE),
    'Bond market at a standstill': (M, 'Secondary bond market.', None),
    'rupee closes at 332.62/72': (M, '25 Nov rupee close.', None),
    'Foreign remittances expected to hit record': (M, 'Remittances seen at a record $9 b this year; $7.6 b so far.', None),
    'Ambeon ties private placement': (M, 'Ambeon Capital Rs 4 b rights issue and linked private placement.', None),
    'Tea exports fall 7%': (M, 'October tea exports.', None),
    'Inflation control raised in Parliament': (M, 'Former Finance Minister questions the rise in inflation to 8.5% and CBSL policy.', None),
    EXPORTS: (M, 'Exports reach a record $15.28 b in 10 months; October above $1.62 b.', None),
    'Exports climb 6% to over': (M, 'Same EDB export figures.', EXPORTS),
    'total exports record positive 6%': (M, 'Same EDB export figures.', EXPORTS),
    'Breaks Through $15 Bn Export Barrier': (M, 'Same EDB export figures.', EXPORTS),
    'goods exports rise 9.65-pct': (M, 'Same EDB release: October goods exports.', EXPORTS),
    'services exports rise 18.87-pct': (M, 'Same EDB release: October services exports (financial services up 53%).', EXPORTS),
    'revises down 2026 export revenue target': (M, 'Same EDB briefing: 2026 target cut to $18.5 b from $20 b.', EXPORTS),
    # Macro
    'Global sovereigns': (X, 'Fitch neutral 2027 outlook for sovereigns; higher yields pressure indebted sovereigns.', None),
    TARIFFS: (X, 'New US tariffs on major trading partners; Sri Lanka spared.', None),
    'US announces new tariffs': (X, 'Same US tariff announcement.', TARIFFS),
    'US Unveils New Tariffs': (X, 'Same US tariff announcement.', TARIFFS),
    'SriLankan Airlines adds fuel surcharge': (X, 'National carrier lost $35 m in the first half; fuel surcharge to break even by March (SOE finances).', None),
    LAND: (X, 'President: tax concessions not enough; faster land release for investors; unspent funds back to Treasury.', None),
    'Tax concessions alone insufficient': (X, 'Same Finance consultative committee meeting.', LAND),
}
EXCLUDE = {
    'Budget 2027 targets capital market reform': 'Pre-Budget preview: a forum speech before the 12 Nov Budget (Budget rule: no previews).',
    'Janashakthi Life spearheads': 'Sponsorship item available before the 25 Nov send and not in that edition; the gate does not carry it forward.',
    'Third perspective reveals awful truth of Budget': 'Budget commentary.',
    'poor left out of recovery': 'Budget commentary.',
    'fails to address unemployment': 'Budget commentary.',
    '2027 Budget lays groundwork': 'Budget forum remarks (left out on 25 Nov too).',
    'lost decade': 'Commentary.',
    'Less goods, not just more money': 'Opinion column on CBSL policy.',
    'SLID-Frankfurt School': 'Training programme notice.',
    'Rupavahini improves financial performance': 'State broadcaster results; not financial sector.',
    'faster district projects': 'Development spending remarks; not financial.',
    'cheap tea imports': 'Plantation lobby on tea imports; not financial.',
    'SL to receive $ 30 m from OPEC Fund': 'OPEC Fund loan ' + SENT25,
    'East Container Terminal': 'Port operations; not financial.',
    'Port City Colombo': 'Port City investor promotion; not financial.',
    'Port of Colombo eyes': 'Port logistics; not financial.',
    'Global stocks slide': 'Foreign market.',
    'Tokyo Cement profit falls 13%': 'Same Tokyo Cement results and figures ' + SENT25,
    'reserve ratio hike to lock up Rs140bn': 'SRR cost analysis ' + SENT25,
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
ACCEPT = {}  # no publisher coverage issues today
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
