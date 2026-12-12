"""Signed decisions for Tuesday 8 December 2026 (covers news after the 7 Dec send at 11:57 and 8 Dec).

Inclusive; Budget kept to the financial domain; repeats of the 2-7 Dec editions and duplicates out;
other papers' reports linked. The IMF's 2026 Article IV staff report (published over the weekend)
carries new findings: NDB's capital and deposits after the fraud, control gaps at the banks the
money passed through, the housing-bank mergers, inflation volatility, revenue strategy and FDI.
Corrected a wrong sent match: the IMF's inflation-volatility table (not the 7 Dec rate advice).
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-12-08/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT7 = 'sent on 7 Dec.'
NDB = 'IMF reveals NDB capital hit'
CSE = 'CSE opens week in red'
RES = 'reserve assets increase to USD 7.25 billion'
CENSUS = 'President orders islandwide Economic Census, first in over a decade'
ICEMAN = 'C.W. Mackie completes Rs. 776 m acquisition'

INCLUDE = {
    # CBSL & Bank Supervisory
    NDB: (K, 'IMF staff report: NDB capital ratio 15.3% at end-June (15.9% before the fraud), deposit withdrawals only partly reversed.', None),
    'CBSL checks find control gaps at banks used to route NDB fraud funds': (K, 'Same IMF report: CBSL spot checks found control gaps at the banks the fraud money passed through.', NDB),
    'housing bank takeovers must not pass weaknesses': (K, 'IMF on the merger of the two state housing banks into BOC and People’s Bank.', None),
    'HNB Life’s Fitch rating upgraded': (K, 'Fitch upgrades HNB Life to A+(lka).', None),
    'FinLit Quiz Contest': (K, 'CBSL financial-literacy quiz in the Eastern Province (second look).', None),
    # Banking sector developments
    'BOC seeks to unlock': (B, 'BOC export-banking support.', None),
    'organises industry exposure to university of Sri Jayewardenepura': (B, 'People’s Bank programme for undergraduates.', None),
    'Sampath Bank Private Banking partners Mercedes-Benz Fashion Week': (B, 'Sampath private banking sponsorship.', None),
    'Add Happy to Christmas with HNB': (B, 'HNB card campaign (not sent before; the 27 Nov HNB item was a concert).', None),
    # Other financial
    'Allianz Lanka brings together industry leaders': (O, 'Insurer risk forum.', None),
    'Alliance Finance and Micro Cars': (O, 'Finance company vehicle-leasing partnership.', None),
    'Lanka Ventures, LVL Energy Fund appoint': (O, 'Listed venture-capital company board change (ex-HDFC Bank CEO).', None),
    # Markets and external
    RES: (M, 'Official reserves $7,255 m at end-November, up $151 m (second look).', None),
    'reserve assets rose to US$ 7.25B': (M, 'Same reserves release.', RES),
    'inflation most volatile among 34 inflation targeters': (M, 'IMF staff report: Sri Lanka has the most volatile inflation of 34 inflation targeters (the system matched it to the 7 Dec rate advice).', None),
    CSE: (M, 'Monday 7 Dec CSE close.', None),
    'Bond market starts week on slow note': (M, 'Monday bond session.', None),
    'rupee closes at 333.00/10': (M, 'Monday rupee close and bond yields.', None),
    ICEMAN: (M, 'Listed C.W. Mackie buys control of Iceman cold-chain firms (second look).', None),
    'C W Mackie buys Iceman': (M, 'Same deal.', ICEMAN),
    # Macro and fiscal
    'Budget slips to Rs. 78.6 b deficit': (X, 'Fiscal Review: 10-month deficit Rs 78.6 b after October’s Rs 100.9 b gap (new figures; the tax revenue line went out 7 Dec).', None),
    'Vehicle registrations fall 11.9%': (X, 'October vehicle registrations down 11.9%.', None),
    'Customs outperforms revenue goal': (X, 'Customs beat its November target; 11-month revenue Rs 2,454 b.', None),
    'IMF calls for shift from crisis-driven revenue mobilisation': (X, 'IMF Article IV on the medium-term revenue strategy and 2027 Budget measures.', None),
    'Policy uncertainty, red tape outweigh tax breaks': (X, 'IMF Article IV on FDI; projects $1.45 b by 2030.', None),
    'Only 35,054 companies disclosed real owners': (X, 'Beneficial-ownership register: one in six companies filed by the deadline (IMF policy memorandum; AML relevance).', None),
    'Rs 11b bailout to clear staff arrears': (X, 'Treasury to pay Rs 11 b of state institutions’ EPF, ETF and gratuity arrears (second look).', None),
    CENSUS: (X, 'Islandwide Economic Census in 2026-27, first since 2013/14 (second look).', None),
    'President orders islandwide Economic Census': (X, 'Same gazette.', CENSUS),
}
EXCLUDE = {
    # Repeats of sent editions
    'Women-led businesses explore capital market': 'CSE forum, ' + SENT7,
    'Committee on Public Finance approves supplementary estimates': 'CoPF approval, ' + SENT7,
    'IMF urges Sri Lanka to tighten fiscal discipline': 'IMF Board statement, sent on 4 Dec.',
    'IMF praises Sri Lanka’s Aswesuma': 'IMF press briefing after the review, ' + SENT7,
    'Central Bank buys US$336mn in November': 'CBSL November dollar purchases, ' + SENT7,
    'safeguard, empower senior citizens': 'Sampath elders programme, sent on 4 Dec.',
    'Reserve assets surpass $ 7.1 b': 'End-October reserves, sent on 1 Dec.',
    'stocks close down 0.38-pct': 'Same Monday session; its S&P SL20 figure (-0.03%, 2.08 points) differs from Daily FT (-0.12%, 7.51 points).',
    # Opinion, commentary and Budget commentary
    'Rs. 3,800 b stress test': 'Budget commentary (opinion piece on the 2027 borrowing plan).',
    'Sri Lanka beyond IMF: Stay, leave or rewrite': 'Opinion.',
    'Growth deadlock': 'Opinion series.',
    'Water tariffs are enough': 'Opinion on water utility finances.',
    'Tax filing should be simple': 'Editorial.',
    'Offshore petroleum in SL': 'Energy law feature.',
    'Expenditure heads of Public Administration and Labour': 'Budget committee-stage vote outside the financial domain.',
    # Not the financial domain
    'Police freeze Rs. 63 million': 'Drug-trafficker asset freeze (crime).',
    '25 public sector digital champions': 'Public-sector training.',
    'Aon launches insurance scheme for data centres': 'Foreign insurance product; no Sri Lankan link.',
    'Imported dried chilli prices': 'Food prices.',
    'Govt. raises Cabinet approval thresholds': 'Public procurement rules (left out on 7 Dec).',
    'NOROCHCHOLAI COAL LOSSES': 'Power-plant coal losses.',
    'SL targets higher female workforce participation': 'Labour market.',
    'demographic time bomb': 'Demographics feature.',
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
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'Collected from the site-wide RSS feed (13 pages, pagination complete); five items had no text.',
        'INVALID_ARTICLE_EXTRACTION': ('Five empty feed items checked by hand: two cartoons and the 7 Dec data notes (exchange rates, '
                                       'coconut prices, share-market statistics). No news article lost.'),
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of those five items.',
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
