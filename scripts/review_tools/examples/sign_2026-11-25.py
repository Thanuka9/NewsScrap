"""Signed decisions and coverage for Wednesday 25 November 2026 (covers 23 Nov after its send, and 24-25 Nov).

Inclusive; Budget kept to the financial domain (forums, reactions and commentary out);
repeats of the 11 to 23 Nov editions and duplicates out; other papers' reports linked.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-11-25/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT11, SENT12, SENT17, SENT19, SENT23 = 'sent on 11 Nov.', 'sent on 12 Nov.', 'sent on 17 Nov.', 'sent on 19 Nov.', 'sent on 23 Nov.'

INCLUDE = {
    # CBSL & Bank Supervisory
    'SRR hike to cost banks Rs. 12 b': (K, 'SRR rise locks about Rs 140 b of bank funds and costs banks about Rs 12 b a year; CBSL dollar buying.', None),
    'SRR hike to cost banks about Rs.12bn': (K, 'Same SRR cost analysis.', 'SRR hike to cost banks Rs. 12 b'),
    'Bank of Ceylon to list 13-pct debentures': (K, 'Bank of Ceylon lists Basel III debentures (bank capital).', None),
    # Banking sector developments
    'Card fraud victims foot the bill': (B, 'Cardholders defrauded abroad bear losses while regional regulators shift them to banks; complaints up 80%.', None),
    'DFCC Bank launches Christmas Card Campaign': (B, 'DFCC Bank card seasonal campaign.', None),
    'ComBank cards bring festive savings': (B, 'Commercial Bank card seasonal offers.', None),
    'SDB Bank and Ideal Motors sign partnership': (B, 'SDB bank vehicle financing partnership.', None),
    'NSB GeDora partners with Construction Expo': (B, 'NSB housing loan promotion at Construction Expo 2027.', None),
    'PayMedia wins Sustainable FinTech Innovation Award': (B, 'Fintech award.', None),
    'Fisheries Sector to Receive Rs. 500 Million Concessionary Loan': (B, 'Rs 500 m concessionary 5% loan scheme for fishing vessels from January.', None),
    # Other financial
    'PMF Finance delivers strong first-half': (O, 'Finance company first-half results.', None),
    'CCF secures $ 6 m GGSF facility': (O, 'Commercial Credit and Finance gets a $6 m Incofin facility for women entrepreneurs.', None),
    'HNB Life celebrates multiple wins': (O, 'Insurer sales awards.', None),
    # Markets and external (24 Nov was a Poya holiday: Monday 23 Nov is the latest session)
    'stocks close down 0.60-pct, turnover Rs1.05bn': (M, 'Monday 23 Nov CSE session.', None),
    'CSE opens week in red, down 0.6%': (M, 'Same Monday session.', 'stocks close down 0.60-pct, turnover Rs1.05bn'),
    'Indices close in red': (M, 'Same Monday session.', 'stocks close down 0.60-pct, turnover Rs1.05bn'),
    'Dull investor sentiment': (M, 'Same Monday session.', 'stocks close down 0.60-pct, turnover Rs1.05bn'),
    'rupee closes at 332.55/60': (M, 'Monday 23 Nov rupee close.', None),
    'Bond yields increase marginally across the curve': (M, 'Bond market after the rate hike.', None),
    'Foreign outflows from Sri Lanka rupee bonds continue': (M, 'Fifth week of foreign outflows from rupee bonds.', None),
    'Iconic Trust sells Rs. 1.2 b stake in Sierra Cables': (M, 'Rs 1.2 b sale of Sierra Cables shares.', None),
    'Sierra Cables public stake rises': (M, 'Same Sierra Cables sale.', 'Iconic Trust sells Rs. 1.2 b stake in Sierra Cables'),
    'Tokyo Cement strengthens market position': (M, 'Listed-company results.', None),
    'Tokyo Cement Group strengthens market position': (M, 'Same Tokyo Cement results.', 'Tokyo Cement strengthens market position'),
    'defends tourism revenue math': (M, 'Government defends tourism earnings estimates.', None),
    'On Track for Record Tourist Arrivals': (M, 'Same tourism figures.', 'defends tourism revenue math'),
    # Macro
    'NCPI inflation climbs to 8.5%': (X, 'NCPI inflation rises to 8.5% in October, a 41-month high.', None),
    'national inflation rises to 41-month high': (X, 'Same NCPI release.', 'NCPI inflation climbs to 8.5%'),
    'October inflation at a high of 8.5': (X, 'Same NCPI release.', 'NCPI inflation climbs to 8.5%'),
    'Inflation rate surges to 8.5% in October': (X, 'Same NCPI release.', 'NCPI inflation climbs to 8.5%'),
    'Govt. seeks IMF waivers for missed targets': (X, 'Government asks the IMF to waive missed EFF targets and change the rest, before the 2 Dec Board.', None),
    'ADB approves $ 200 m loan to boost MSME financing and resilience': (X, 'ADB Board approves the $200 m MSME financing loan (follow-up to the 11 Nov Cabinet approval).', None),
    'ADB approves US$ 200 Mn loan': (X, 'Same ADB loan.', 'ADB approves $ 200 m loan to boost MSME financing and resilience'),
    'ADB approves $200mn loan': (X, 'Same ADB loan.', 'ADB approves $ 200 m loan to boost MSME financing and resilience'),
    'ADB Approves $200 Million Loan': (X, 'Same ADB loan.', 'ADB approves $ 200 m loan to boost MSME financing and resilience'),
    'ADB approves $200 million loan': (X, 'Same ADB loan.', 'ADB approves $ 200 m loan to boost MSME financing and resilience'),
    'ADB approves $200m to boost Lanka': (X, 'Same ADB loan.', 'ADB approves $ 200 m loan to boost MSME financing and resilience'),
    'ADB approves $ 200 m loan to boost MSMEs': (X, 'Same ADB loan.', 'ADB approves $ 200 m loan to boost MSME financing and resilience'),
    'ADB’s US$ 200mn package to ease credit': (X, 'Same ADB loan.', 'ADB approves $ 200 m loan to boost MSME financing and resilience'),
    'Cabinet clears $30m OPEC Fund loan': (X, 'Cabinet approves a $30 m OPEC Fund loan for structural reforms.', None),
    'Sri Lanka to obtain US$ 30 Mn OPEC Fund loan': (X, 'Same OPEC Fund loan.', 'Cabinet clears $30m OPEC Fund loan'),
    'Cabinet Greenlights US$ 30 Million OPEC': (X, 'Same OPEC Fund loan.', 'Cabinet clears $30m OPEC Fund loan'),
    'Obtaining assistance from the OPEC fund': (X, 'Same OPEC Fund loan.', 'Cabinet clears $30m OPEC Fund loan'),
    'IRD’s Rs. 500,000 cash rule': (X, 'IRD rule disallowing cash payments above Rs 500,000 as a tax deduction.', None),
    'SL, Thailand move to advance FTA': (X, 'Sri Lanka–Thailand free trade agreement talks.', None),
}
EXCLUDE = {
    'From economic stabilisation to economic transformation': 'Budget commentary.',
    'Making aspiration affordable again': 'Budget commentary.',
    'From economic recovery to better livelihoods': 'Budget commentary.',
    'US Treasury yields dip': 'Foreign market.',
    'Deloitte Sri Lanka examines Budget 2027': 'Budget forum.',
    'productivity-driven reforms beyond construction-led growth': 'Chamber AGM remarks.',
    'Bank of Ceylon partners Daily FT and CICRA': 'BOC cyber summit partnership ' + SENT12,
    'HNB advances Lanka’s export ambitions': 'HNB exporters’ forum ' + SENT17,
    'When love has no recognition': 'Not financial.',
    'Sajith urges FTAs': 'Political remarks.',
    'Parliament panel calls for EV tax incentives': 'Not financial.',
    'Budget 2027 to stimulate business and jobs: Treasury': 'Budget forum remarks.',
    '2027 Budget lays groundwork for business growth': 'Budget forum remarks.',
    'Bring online gaming into Sri Lanka’s tax net': 'Think-tank proposal.',
    'single gross revenue tax for gaming': 'Think-tank proposal.',
    'in danger of losing GSP concession': 'Political remarks.',
    'Pushes Ahead with GSP+ Discussions': 'Trade preference talks; not financial.',
    'lawmaker questions central bank rate, SRR hike': 'Political remarks in Parliament.',
    'key factors behind CEB losses': 'Political remarks; CEB loss sent on 20 Nov.',
    'SL awaits final IMF board approval on 2 Dec': 'IMF review date ' + SENT23,
    'Tax net widening cannot be quantified': 'Commentary.',
    'Falcon Valley Hydro rings': 'Listing ceremony; the listing ' + SENT19,
    'Atarah Capital completes 7th Equity Listing': 'Adviser promotion; the Falcon Valley listing ' + SENT19,
    'Foreign-linked loan apps continue to prey': 'Loan-app study ' + SENT23,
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
    'Daily FT': {
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'Two short items (a Budget head passed; an ambassador nomination), checked by hand; not financial.',
        'INVALID_ARTICLE_EXTRACTION': 'The same two short items.',
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of those items; all four discovery surfaces read.',
    },
    'Daily News': {
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'Website behind a Cloudflare check; collected from the site-wide RSS feed, read to the window start.',
        'INVALID_ARTICLE_EXTRACTION': 'Short feed items: cartoons, an obituary, police training, a CIA breach wire, cinnamon GI, US embassy notice, '
                                      'Pakistan wire, a road closure, a powerlifter, an oil spill and a one-line capital spending note; none financial.',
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
