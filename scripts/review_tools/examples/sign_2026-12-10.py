"""Signed decisions for Thursday 10 December 2026 (covers news after the 9 Dec send at 10:04 and 10 Dec).

Inclusive; repeats of the 30 Nov-9 Dec editions and duplicates out; other papers' reports linked.
Wednesday's CSE close (down 0.17%) and T-bill auction replace Tuesday's, which were sent on 9 Dec.
Debenture oversubscriptions (CBC Finance, Asia Asset Finance) and the EPF RTI figures are new steps
on stories sent earlier. Foreign stories with no Sri Lankan link stay out (US Fed, IIF global debt).
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-12-10/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SANDBOX = 'CBSL eases entry rules for fintech sandbox'
COMBANK = 'ComBank opens 6th dedicated Islamic Banking Counter'
AAFGOV = 'Asia Asset Finance partners Evoke International'
CBCMATARA = 'CBC Finance relocates Matara Branch'
CSE = 'CSE ends down 0.17%, extends losses'
TBILL = 'T-Bill auction take up improves'
ADB = 'growth forecast to 4.3%, holds 2027'
SEC = 'Sent on '

INCLUDE = {
    # CBSL & Bank Supervisory
    SANDBOX: (K, 'CBSL revises its fintech regulatory sandbox with easier entry rules.', None),
    'revamped regulatory sandbox': (K, 'Same CBSL sandbox revision.', SANDBOX),
    'Chanaka Yatawara joins DFCC Bank Board': (K, 'DFCC Bank board appointment (non-independent non-executive director).', None),
    # Banking sector developments
    COMBANK: (B, 'Commercial Bank’s sixth Islamic Banking counter, the first in the Central Region.', None),
    'ComBank opens sixth dedicated Islamic Banking Counter': (B, 'Same counter.', COMBANK),
    'Best Private Bank 2026': (B, 'HNB named Best Private Bank in Sri Lanka by The Asian Banker.', None),
    'MSME push faces bank credit tightening': (B, 'HNB MD: banks may tighten credit over the next 12 months (Budget MSME push; in the financial domain).', None),
    # Other financial
    'InsureMe proposes 100-for-1 share split': (O, 'Listed insurance broker proposes a 100-for-1 share split (H1 results sent on 1 Dec; the split is new).', None),
    'CBC Finance Rs. 1 b debenture issue oversubscribed': (O, 'New step: the Rs 1 b issue (sent 30 Nov, 1 and 3 Dec) is oversubscribed.', None),
    'initial debenture offer oversubscribed': (O, 'New step: Asia Asset Finance’s Rs 2 b initial offer (sent 4 Dec) draws over Rs 3 b.', None),
    'Mercantile Investments powers ahead': (O, 'Finance company first-half results: PAT up 75% to Rs 883 m.', None),
    AAFGOV: (O, 'Asia Asset Finance governance, risk and compliance platform with Evoke International.', None),
    'leads development of governance 360': (O, 'Same platform.', AAFGOV),
    CBCMATARA: (O, 'Finance company branch relocation (Matara).', None),
    'Labour Dept has no count of EPF employers': (O, 'EPF: RTI shows no count of contributing employers; Rs 40.25 b recovered (new figures after the 1 Dec arrears story).', None),
    'Informal lenders charging 100%-400%': (O, 'Samurdhi survey to CoPF: door-to-door lenders at 100-400% interest; microfinance regulation urged.', None),
    'unit trust industry': (O, 'Regulatory framework behind unit trusts (explainer; kept as the system included it).', None),
    # Markets and external
    CSE: (M, 'Wednesday 9 Dec CSE close: ASPI down 0.17% to 20,905.89.', None),
    'CSE consolidates near 20,900': (M, 'Same session.', CSE),
    'close down on blue-chip drag': (M, 'Same session.', CSE),
    'Subdued market catalysts drag CSE': (M, 'Same session.', CSE),
    TBILL: (M, 'Wednesday T-bill auction: yields unchanged; Rs 16.9 b of Rs 60 b sold.', None),
    'sells only 28.21-pct of offered Treasury bills': (M, 'Same auction.', TBILL),
    'rupee closes at 333.05/15': (M, 'Wednesday rupee close and bond yields.', None),
    'Tourist arrivals in December near 50,000': (M, '49,470 tourist arrivals in the first six days of December.', None),
    # Macro and fiscal
    ADB: (X, 'ADB Asian Development Outlook: Sri Lanka 2026 growth raised to 4.3%, 2027 held at 4%.', None),
    'ADB projects 4.3% growth': (X, 'Same ADB outlook.', ADB),
    'ADB revises Sri Lanka’s 2026 economic growth forecast': (X, 'Same ADB outlook.', ADB),
    'Growth in developing Asia and the Pacific holds steady': (X, 'Same ADB outlook (regional).', ADB),
    'ADB urges governments to prepare for 2027 food, fuel': (X, 'Same ADB outlook (price-pressure warning).', ADB),
    'Rs. 23.4 billion supplementary estimate': (X, 'CoPF approves a Rs 23.4 b 2026 supplementary estimate: Aswesuma, Rs 7 b for HDFC Bank, NSB interest subsidies.', None),
    'ADB provides US$100 Mn to transform': (X, 'New step: the $100 m ADB agriculture loan (Cabinet 2 Dec, ADB Board 4 Dec) signed on 8 Dec; credit through 13 financial institutions.', None),
    'Commonwealth Secretariat scrutinises': (X, 'Public debt management reforms reviewed with the Commonwealth Secretariat; 2027 technical cooperation with ADB.', None),
}
EXCLUDE = {
    # Repeats of sent editions and superseded figures
    'CSE ends down 0.4%, dips below 21,000': 'Tuesday 8 Dec session, sent on 9 Dec.',
    'Indices close in red': 'Tuesday 8 Dec session (turnover Rs 5.7 b), sent on 9 Dec.',
    'Bond yields continue to trade mixed': 'Tuesday’s bond session; Wednesday’s yields are in the rupee close and T-bill report.',
    'Secondary market extends muted tone': 'Tuesday’s bond session; Wednesday’s yields are in the rupee close and T-bill report.',
    'Seylan Bank and ADB partner': 'Seylan joins the ADB trade finance programme, sent on 30 Nov.',
    'Women-led businesses explore capital market routes': 'CSE women-led business forum, sent on 7 Dec.',
    'CoPF approves Rs. 260 b for post-Ditwah': 'Ditwah supplementary estimate, sent on 9 Dec.',
    '$ 36 b export ambition by 2030': 'Export revenue target, sent on 9 Dec.',
    # Opinion
    'After 17 IMF programs': 'Opinion column.',
    'Economic establishment and coming storm': 'Opinion column.',
    '$ 350-400 m bottleneck': 'Opinion on port logistics.',
    # Foreign, no Sri Lankan link
    'US Fed raises interest rates': 'US Federal Reserve decision; no Sri Lankan link (foreign stories stay out).',
    'Global debt hits record': 'IIF global debt data; no Sri Lankan link.',
    'Trump family': 'US crypto wealth story.',
    'Nvidia CEO': 'US corporate pay.',
    'EU gas reserves': 'European gas storage.',
    # Not the financial domain
    'Keeri Samba': 'Food prices.',
    'Infosys': 'Government digital-ID contract (Infosys); not the financial domain.',
    'Tea Imports for re-exports': 'Tea trade.',
    'tighter blend rules': 'Tea trade.',
    'Rajanathan': 'Publishing.',
    'multimodal logistics park': 'Port logistics investment; not the financial domain.',
    'President revises institutions and functions': 'Ministry functions.',
    'switch networks without changing numbers': 'Telecoms.',
    'procurement thresholds': 'Public procurement limits.',
    'BIA expansion': 'Airport contract.',
    'EDB guides Trincomalee': 'Agricultural exports.',
    'quality of life, not': 'PM remarks; not the financial domain.',
    'spin off East Container Terminal': 'Port restructuring.',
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
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'Collected from the site-wide RSS feed (24 pages, pagination complete); eight items had no usable text.',
        'INVALID_ARTICLE_EXTRACTION': ('Eight items checked: two cartoons, a photo of the day, the 9 Dec coconut-price and share-market '
                                       'statistics pages, a 47-word CFMOTO showroom notice, and the untitled 9 Dec item (an art-exhibition '
                                       'notice, accepted on 9 Dec). No news article lost.'),
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of those eight items.',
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
