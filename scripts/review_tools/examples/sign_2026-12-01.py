"""Signed decisions for Tuesday 1 December 2026 (covers 30 Nov after its 11:35 send, and 1 Dec).

Inclusive; Budget kept to the financial domain; repeats of the 27 and 30 Nov editions and
duplicates out; other papers' reports linked.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-12-01/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT20, SENT30 = 'sent on 20 Nov.', 'sent on 30 Nov.'
CCPI = 'CCPI inflation jumps to 9.4%'
CSE = 'CSE begins week down 0.4%'
CA = 'Current account in red for second straight month'
PMI = 'Construction PMI expands at slower rate'
INSUREME = 'InsureMe doubles H1 profit'
JAFFERJEE = 'Jafferjee calls for housing finance overhaul'
SLICG = 'Sri Lanka Insurance General shines at SLIM'

INCLUDE = {
    # CBSL & Bank Supervisory (NBFI ratings go here)
    'CBC Finance’s Rs1bn debenture issue rated': (K, 'Fitch rates CBC Finance’s Rs 1 b debentures A-(lka) (new: the rating of the issue sent on 30 Nov).', None),
    # Banking sector developments
    'Sampath Bank strengthens vehicle financing': (B, 'Sampath Bank vehicle financing partnership.', None),
    'Sampath Bank leads discourse': (B, 'Sampath Bank economic forum.', None),
    'Seylan Bank partners with Play.Book': (B, 'Seylan Bank platform partnership.', None),
    'People’s Credit Cards unveils': (B, 'People’s Bank card festive promotion.', None),
    'HNB Accept wins Financial Inclusion Award': (B, 'HNB merchant-payments product wins a fintech financial inclusion award.', None),
    'Top 5% corner 39% of home loans': (B, 'Home loans concentrated among top earners; luxury condos’ tax holidays.', None),
    # Other financial
    INSUREME: (O, 'InsureMe H1 profit doubles; revenue +38%.', None),
    'Abans Finance posts strong 1H': (O, 'Finance company first-half results.', None),
    'UB Finance opens new Nittambuwa branch': (O, 'Finance company new branch.', None),
    'SANASA Life brings reading': (O, 'Insurer community programme.', None),
    SLICG: (O, 'Insurer sales awards.', None),
    JAFFERJEE: (O, 'Housing finance reform: mortgage guarantees, securitisation and EPF use.', None),
    'Channel EPF savings into home loans': (O, 'Same Jafferjee talk.', JAFFERJEE),
    'Reverse mortgages could unlock': (O, 'Same Jafferjee talk.', JAFFERJEE),
    'Govt. considering increase in EPF contributions': (O, 'Government considering higher EPF contributions.', None),
    'Rs 25.4 b in EPF arrears': (O, 'Rs 25.4 b of EPF arrears to be recovered.', None),
    'Sajith queries Govt over EPF, ETF': (O, 'Opposition Leader asks about EPF/ETF losses under the debt restructuring.', None),
    # Markets and external
    'Reserves rise to $ 7.1 b': (M, 'Official reserves $7.1 b; rupee down 6.9% this year.', None),
    CA: (M, 'October current account deficit $130 m; Jan-Oct deficit $550 m.', None),
    'current account deficit narrows in Oct': (M, 'Same release.', CA),
    'November tourist arrivals hold level': (M, 'November tourist arrivals flat on last year.', None),
    CSE: (M, 'Monday 30 Nov CSE close.', None),
    'CSE ends November on a positive monthly note': (M, 'Same session (same index figures).', CSE),
    'Bond market activity at a standstill': (M, 'Bond market.', None),
    'rupee at 332.95/333.15': (M, 'Monday 30 Nov rupee close.', None),
    'WindForce to raise Rs. 5.5 b via Rights': (M, 'WindForce Rs 5.5 b rights issue.', None),
    'LAUGFS Gas FY26 group net loss widens': (M, 'Laugfs Gas FY26 loss Rs 4.99 b (new figures after the CSE suspension notice sent on 30 Nov).', None),
    'SEC reprimands Richard Pieris Securities': (M, 'SEC reprimands a stockbroker over KYC lapses.', None),
    'refused costly loans after testing market rates': (M, 'Treasury: tested a second domestic dollar bond and refused costly borrowing (new detail beyond the 30 Nov T-bill item).', None),
    # Macro
    CCPI: (X, 'CCPI inflation 9.4% in November; food 11.4%.', None),
    'Headline Inflation Rises to 9.4%': (X, 'Same CCPI release.', CCPI),
    'Colombo inflation rises to 9.4%': (X, 'Same CCPI release.', CCPI),
    'inflation rises to 41-month high in November': (X, 'Same CCPI release.', CCPI),
    'Inflation Climbs to 9.4%': (X, 'Same CCPI release.', CCPI),
    'Inflation surges to 9.4%': (X, 'Same CCPI release.', CCPI),
    'Sinopec and Lanka IOC Slash Fuel Prices': (X, 'Sinopec and Lanka IOC follow CPC’s petrol cut (new: CPC’s cut was sent on 30 Nov).', None),
    'Vehicle imports continue slide': (X, 'Vehicle imports at a 2026 low in October.', None),
    PMI: (X, 'Construction PMI expands more slowly in October.', None),
    'construction activity PMI expands at slower rate': (X, 'Same PMI.', PMI),
}
EXCLUDE = {
    'shares close 0.39-pct lower': 'Same Monday session; its S&P SL20 figure (-0.30%, 6,021) differs from CSE data (-0.81%, 5,990); Daily FT used.',
    'Windforce’s Green bond issue proves of interest': 'Monday market report; Daily FT session report used.',
    'stocks up 0.14-pct': 'Intraday.',
    'rupee at 333.05/25': 'Morning quote; the close is included.',
    'SCB’s Metzger upbeat': 'Standard Chartered roundtable ' + SENT30,
    'can take off faster than many think: StanChart': 'Standard Chartered roundtable ' + SENT30,
    'Democracy strong, investment reforms needed': 'Standard Chartered roundtable ' + SENT30,
    'HNB General Insurance upgraded': 'Fitch insurer upgrades ' + SENT20,
    'RDB Bank records 47% PAT growth': 'RDB results ' + SENT30,
    'S&P upgrades Sri Lanka’s sovereign rating': 'S&P upgrade ' + SENT30,
    'IRD holds off tax return penalties': 'Tax return deadline ' + SENT30,
    'Better Credit Rating, Despite Tough Road': 'Editorial on the S&P upgrade.',
    'planned attempt to push the country into economic crisis': 'Political remarks.',
    'Rural Development Ministry claims': 'Spending claims; not financial.',
    'Namal alleges govt.': 'Political remarks.',
    'Hambantota Port handles five million': 'Port operations; not financial.',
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
        'INVALID_ARTICLE_EXTRACTION': ('Twelve short feed items checked by hand: cartoons, obituaries, a sermon notice, a beach clean-up, '
                                       'an expressway note, a foreign wire, and data notes (exchange rates, coconut prices, CSE statistics, '
                                       'Colombo inflation, construction PMI) whose news is covered by other papers in this edition.'),
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of those short items.',
    },
    'Ceylon Today': {
        'COLLECTOR_HEALTH:PARTIAL_ERROR': ('Finance section listing pages failed to page; the WordPress feed was read completely '
                                           '(100 posts back to 30 Oct, pagination complete), so no article was missed.'),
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
