"""Signed decisions for Friday 11 December 2026 (covers news after the 10 Dec send at 09:31 and 11 Dec).

Inclusive; repeats of the 30 Nov-10 Dec editions and duplicates out; other papers' reports linked.
Thursday 10 Dec's CSE close fell 0.17% again (34.87 points to 20,871.02, Rs 3.7 b turnover); the system
marked two of its reports as already sent because Wednesday's sent close was also down 0.17%. They are
signed in here. The Fed hike is in this time because CAL and EconomyNext set out its effect on Sri Lanka.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-12-11/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SCAM = 'Online scam operations'
CSE = 'CSE ends down 0.17% on mixed sentiment'
BOND = 'Bond market yields steady ahead of Rs. 240 b'
FED = 'Fed hike could add pressure on rupee'
EV = 'Finance Ministry formulating new tax policy for electric vehicles'

INCLUDE = {
    # CBSL & Bank Supervisory (financial crime)
    SCAM: (K, 'CoPF chair: scam operators not yet prosecuted; the Gambling Regulatory Authority has no regulations yet.', None),
    'scam capital': (K, 'Same parliamentary warning on scam operators.', SCAM),
    # Banking sector developments
    'Bank of the Year – Sri Lanka 2026': (B, 'Bank of Ceylon named Bank of the Year by The Banker.', None),
    'Lankaputhra Bank loan irregularities': (B, 'COPE: RDB made Rs 784 m extra provisions for Lankaputhra Development Bank NPLs taken over in the merger.', None),
    'earnings rebound as headwinds peak': (B, 'First Capital Research: banks set for a 2027 earnings rebound; SRR hike locks up Rs 140 b.', None),
    'People’s Bank clinches': (B, 'People’s Bank wins four Gazet International awards.', None),
    'Sampath Bank wins Best Private Banking': (B, 'Sampath Bank private banking award (The Asian Banker).', None),
    'Private Banking Centre in Ratnapura': (B, 'Sampath Bank private banking centre, Ratnapura.', None),
    'HNB and MDF': (B, 'HNB and MDF (Australia-funded) agreement on agricultural export finance.', None),
    'ComBank pledges catalytic role': (B, 'Commercial Bank at the Sustainability Summit it presents (announced 27 Nov; the summit is new).', None),
    # Markets and external (before the Amana Takaful key: the Daily Mirror market report names it)
    CSE: (M, 'Thursday 10 Dec CSE close: ASPI down 0.17% to 20,871.02 on Rs 3.7 b turnover (a different session from the one sent on 10 Dec).', None),
    'stocks close down 0.17-pct, insurance sector': (M, 'Same Thursday session.', CSE),
    'Amana takaful lifts CSE turnover': (M, 'Same Thursday session (10 Dec, Rs 3.74 b turnover).', CSE),
    BOND: (M, 'Thursday bond market ahead of the Rs 240 b Treasury bond auction.', None),
    'cash buffer faces Rs. 240bn': (M, 'Same Rs 240 b bond auction.', BOND),
    'rupee at 333.10/15': (M, 'Thursday rupee close and bond yields.', None),
    FED: (M, 'CAL Research: the Fed hike could pressure the rupee and raise external borrowing costs.', None),
    'EXPLAINER – U.S. rate hike': (M, 'Same Fed hike, its effect on Sri Lanka.', FED),
    'Business sentiment slips in 3Q': (M, 'CBSL Business Outlook Survey, Q3.', None),
    'China+1 opportunities': (M, 'EDB: China trade $5.43 b in 2025, exports $278.6 m (kept as the system included it).', None),
    # Other financial
    'Amana Takaful': (O, 'Janashakthi buys 25.44% of Amana Takaful for Rs 2.21 b, taking its holding to 28%.', None),
    'LB Finance Rs. 7 b debenture listing': (O, 'New step: CSE approves listing of LB Finance’s Rs 7 b debentures (the raise was sent on 2 Dec).', None),
    'Assetline Finance relocates Deniyaya': (O, 'Finance company branch relocation (Deniyaya).', None),
    'NDB Wealth Money Fund': (O, 'Fitch assigns the Rs 51 b NDB Wealth Money Fund AA+f(lka).', None),
    'CDS and Lanka Milk Foods': (O, 'CSE’s depository subsidiary to act as registrar for a listed company.', None),
    # Macro and fiscal
    '27.4bn supplementary estimates': (X, 'New figure: the Rs 4 b Maha fertiliser estimate (the Rs 23.4 b estimate was sent on 10 Dec).', None),
    EV: (X, 'Finance Ministry drafting a new vehicle and EV tax policy after the IMF asked for the import surcharge to go (new step after 7 Dec).', None),
    'Ways and Means Committee scrutinises EV imports': (X, 'Same committee session.', EV),
    'New tax policy on vehicle imports and EV': (X, 'Same committee session.', EV),
    'Electric vehicle imports rise in Sri Lanka': (X, 'Same committee session.', EV),
    'President vows no reversal of anti-graft drive': (X, 'SOE losses (SriLankan over Rs 500 b, Mattala Rs 70 b) cited (kept as the system included it).', None),
}
EXCLUDE = {
    # Repeats of sent editions and superseded figures
    'Indices close in red': 'Wednesday 9 Dec session (turnover Rs 1.8 b), sent on 10 Dec.',
    'Quiet mode prevails in secondary market': 'Wednesday 9 Dec bond session (T-bill auction day), sent on 10 Dec.',
    'relaxes FinTech sandbox': 'CBSL sandbox revision, sent on 10 Dec; no new figures.',
    'Samurdhi survey flags': 'Samurdhi microfinance survey, sent on 10 Dec with the same figures (92,454 families, 10,364 borrowers).',
    'US $ 100mn ADB loans': 'ADB agriculture loan signing, sent on 10 Dec.',
    'export earnings to USD 36 billion': 'Export revenue target, sent on 9 Dec.',
    'Women-led businesses explore capital market': 'CSE women-led business forum, sent on 7 Dec.',
    # Opinion and editorials
    'Trade, not aid': 'Opinion column.',
    'Counting the cost, not yet the value': 'Opinion column on the tax expenditure statement.',
    'migration dividend': 'Opinion column.',
    'climate disclosure matters': 'Opinion column.',
    'Trade as an engine of growth': 'Opinion column.',
    'A welcome assurance': 'Editorial.',
    'Monetary tightening across the world': 'Editorial on the Fed hike (CAL’s note on its Sri Lankan effect is in).',
    'siding with finance companies': 'Political remarks by a party organiser; no new facts.',
    '30-pct crypto tax': 'Budget debate remarks.',
    'MSMEs get funding, budget insights': 'Budget forum.',
    # Foreign, no Sri Lankan link
    'digital euro': 'Euro-area payments; no Sri Lankan link.',
    'EU floats funding Ukraine': 'EU budget; no Sri Lankan link.',
    'Oil drifts down': 'Crude oil prices.',
    # Not the financial domain
    'national cyber security operations centre': 'Government cyber security; no financial link (editor, 9 Dec 2026).',
    'Infosys': 'Government digital-ID contract (Infosys); not the financial domain.',
    'Digital Identity Program': 'Government digital-ID contract; not the financial domain.',
    'BIA expansion': 'Airport contract.',
    'Hoteliers back': 'Airport and expressway projects.',
    'nicotine pouches': 'Tobacco excise lobbying.',
    'Legal cigarette trade': 'Tobacco industry study.',
    'Only 3% of Digital Ministry': 'Ministry spending; not the financial domain.',
    'Norwood PS': 'Local council budget.',
    'Cargills Food City': 'Retail promotion.',
    'EDB guides Trincomalee': 'Agricultural exports.',
    'power bills with state monopoly': 'Electricity sector.',
    'Kalubowitiyana': 'State tea factory results; not the financial sector.',
    'TAGS Awards': 'Accounting reporting awards.',
    'Drug Smuggling': 'Law enforcement.',
}
STANDALONE = {'Private Banking Centre in Ratnapura'}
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
            # Two developments the pipeline would join on shared names (Sampath's award and new centre).
            if key in STANDALONE:
                row['standalone'] = 'yes'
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
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'Collected from the site-wide RSS feed (23 pages, pagination complete); eight items had no usable text.',
        'INVALID_ARTICLE_EXTRACTION': ('Eight items checked: two cartoons, the 9 Dec coconut-price (two) and share-market statistics pages, '
                                       'the 47-word CFMOTO showroom notice, an empty item on the South African High Commissioner’s farewell, '
                                       'and a 33-word Moratuwa arts-society AGM notice. No financial news lost.'),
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
