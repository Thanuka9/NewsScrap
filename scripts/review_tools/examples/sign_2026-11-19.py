"""Signed decisions and coverage for Thursday 19 November 2026.

Inclusive; Budget kept to the financial domain (forums, reactions and commentary out);
repeats of the 13 to 18 Nov editions and duplicates out; other papers' reports linked.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-11-19/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT13, SENT16, SENT17, SENT18 = 'sent on 13 Nov.', 'sent on 16 Nov.', 'sent on 17 Nov.', 'sent on 18 Nov.'

INCLUDE = {
    # CBSL & Bank Supervisory
    'Tax credit lifts DFCC': (K, 'DFCC Bank Q3: pre-tax profit down 23%, shareholder profit up 23% only on a tax credit; trading loss. New facts beyond the 9M results sent on 17 Nov.', None),
    'appetite to lend cools': (K, 'CBSL credit conditions survey: willingness to lend falls to 27.4 in 3Q as loan demand rises.', None),
    'authorised deposit-taking institutions': (K, 'CBSL updates the list of authorised deposit-taking institutions and flags two.', None),
    'Rs3.3mn for AML/CFT lapses': (K, 'FIU fines two reporting institutions Rs 3.3 m for AML/CFT lapses (April-June).', None),
    'FIU collects Rs. 3.3 m in penalties': (K, 'Same FIU penalties.', 'Rs3.3mn for AML/CFT lapses'),
    'FIU imposes penalties on reporting': (K, 'Same FIU penalties.', 'Rs3.3mn for AML/CFT lapses'),
    'Union Bank to seek shareholder approval': (K, 'Union Bank of Colombo seeks approval for a Rs 708 m rights issue (bank capital).', None),
    'Fight Against Crypto Crime': (K, 'Government talks with Chainalysis on tracking crypto crime and money laundering.', None),
    'Crypto and tax compliance': (K, 'Same Chainalysis talks.', 'Fight Against Crypto Crime'),
    # Banking sector developments
    'ComBank makes history': (B, 'Commercial Bank the only Sri Lankan institution among Asia-Pacific top debit card issuers.', None),
    'ComBank becomes only Lankan institution': (B, 'Same ComBank ranking.', 'ComBank makes history'),
    'DFCC Bank and Asia Securities pioneer': (B, 'DFCC Bank and Asia Securities automate receipts for investor payments.', None),
    'BOC goes live with Aurionpro': (B, 'Bank of Ceylon launches a digital cash management platform.', None),
    'BOC conducts Entrepreneur Development': (B, 'Bank of Ceylon entrepreneur development programme.', None),
    'BOC provides opportunities for aspiring': (B, 'Same BOC programme.', 'BOC conducts Entrepreneur Development'),
    'BOC strengthens entrepreneurs': (B, 'Same BOC programme.', 'BOC conducts Entrepreneur Development'),
    'Budget channels Rs. 174 b': (B, 'Budget 2027: Rs 174 b of subsidised SME credit through banks; analysts on bank impact; tighter rules for non-bank lenders.', None),
    # Other financial
    'HNB Finance surpasses Rs. 100 b': (O, 'HNB Finance first-half profit up 50%; assets past Rs 100 b.', None),
    'HNB FINANCE surpasses Rs. 100 billion': (O, 'Same HNB Finance results.', 'HNB Finance surpasses Rs. 100 b'),
    'Sarvodaya Development Finance records': (O, 'Sarvodaya Development Finance first-half PBT Rs 964.92 m.', None),
    'SDF records Rs. 964.92mn': (O, 'Same SDF results.', 'Sarvodaya Development Finance records'),
    'Softlogic Life puts Sri Lanka on the map': (O, 'Softlogic Life recognised for digital and AI insurance.', None),
    'Ceylinco Life cuts carbon emissions': (O, 'Ceylinco Life sustainability report.', None),
    'AIA shines at 17th National Forum': (O, 'AIA insurance advisers recognised at the IASL forum.', None),
    'COPA initiates a Mechanism to repay depositors': (O, 'COPA mechanism to repay depositors of the Gampaha District SANASA Society.', None),
    # Markets and external
    'CSE ends down 1.4%': (M, 'Wednesday 18 Nov CSE session (ASPI down 1.37% to 21,402.76).', None),
    'stocks close down 1.37-pct': (M, 'Same Wednesday session.', 'CSE ends down 1.4%'),
    'Decline in stock trading arrests': (M, 'Same Wednesday session.', 'CSE ends down 1.4%'),
    'Bond yields consolidate; activity moderates': (M, 'Wednesday 18 Nov bond session.', None),
    'rupee closes at 332.73/80': (M, 'Wednesday 18 Nov rupee close.', None),
    'Treasury bill yields steady': (M, 'Weekly Treasury bill auction.', None),
    'Above-band inflation prompts call': (M, 'Inflation above the target band; call for Treasury-CBSL talks.', None),
    'Falcon Valley Hydro to list': (M, 'New listing on the CSE Empower Board.', None),
    'Prime Lands Residencies delivers': (M, 'Listed-company results.', None),
    'SLT Group PAT surges 59.4%': (M, 'Listed-company results: SLT Group nine-month PAT Rs 10.3 b.', None),
    'SLT-MOBITEL shatters SOE stigma': (M, 'Same SLT results.', 'SLT Group PAT surges 59.4%'),
    'Lanka Ashok Leyland reports': (M, 'Listed-company results.', None),
    'Tourist Arrivals In Sri Lanka Close to 2 Million': (M, 'Over 100,000 tourist arrivals in the first half of November.', None),
    '100,000 tourist arrivals in first half': (M, 'Same tourist arrivals.', 'Tourist Arrivals In Sri Lanka Close to 2 Million'),
    'Welcomes Over 102,000 Tourists': (M, 'Same tourist arrivals.', 'Tourist Arrivals In Sri Lanka Close to 2 Million'),
    'Colombo Port records 10% growth': (M, 'Colombo Port transshipment volumes up 10% in ten months.', None),
    # Macro
    'Fitch says Sri Lanka’s 2027 Budget supports debt reduction': (X, 'Fitch Ratings: the 2027 Budget supports fiscal discipline and debt reduction.', None),
    'Fitch Says 2027 Budget Reinforces': (X, 'Same Fitch comment.', 'Fitch says Sri Lanka’s 2027 Budget supports debt reduction'),
    'Fitch backs 2027 budget': (X, 'Same Fitch comment.', 'Fitch says Sri Lanka’s 2027 Budget supports debt reduction'),
    'Fitch thumbs up for Budget': (X, 'Same Fitch comment.', 'Fitch says Sri Lanka’s 2027 Budget supports debt reduction'),
    'Customs achieves over 59-pct': (X, 'Customs revenue: 59% of the November target in 15 days.', None),
    'SriLankan will be restructured': (X, 'SriLankan Airlines restructuring to follow an expert committee (state-owned enterprise debt).', None),
    '23-aircraft fleet no match': (X, 'Same SriLankan statement in Parliament.', 'SriLankan will be restructured'),
    'SriLankan Airlines Eyes Comeback': (X, 'Same SriLankan statement in Parliament.', 'SriLankan will be restructured'),
}
EXCLUDE = {
    'Can Sri Lanka turn ambition into growth': 'Budget commentary.',
    'private sector at heart of tourism': 'Tourism policy; not financial.',
    'Indian stocks': 'Foreign market.',
    'failure to attract foreign investment': 'Political remarks.',
    'Greater tax powers need': 'Tax commentary.',
    'CanCham Sri Lanka builds bridges': 'Trade mission; not financial.',
    'Budget boost for SME listings': 'Budget SME listings ' + SENT16,
    'firecracker': 'Industry tax request; not financial.',
    'GEW Sri Lanka 2026 positions': 'Entrepreneurship event.',
    'Meeting with World Bank': 'Courtesy meeting; no financing decision.',
    'Bandula: NPP left with no alternative': 'Political remarks.',
    'Ravinatha stresses': 'Foreign policy remarks.',
    'Environment Ministry targets': 'Ministry spending; not financial.',
    'Cinema industry': 'Budget sector measure outside the domain.',
    'JXG posts Rs.13 b': 'Janashakthi PLC results ' + SENT18,
    'JXG reports Rs. 13bn': 'Janashakthi PLC results ' + SENT18,
    'Indices close in red': 'Tuesday 17 Nov session ' + SENT18,
    'ASPI down 0.29-pct': 'Intraday market update; the close is included.',
    'rupee at 332.70/80': 'Intraday rupee quote; the close is included.',
    'Cargills, Convenience Foods block trades': 'Monday 16 Nov session ' + SENT17,
    'Cess on 800 imports': 'CESS cut on 800 items ' + SENT13,
}

rows, seen, lead_url = [], set(), {}
for r in queue + trace:
    if r['source_url'] in seen:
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
    'The Morning': {
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'One article failed extraction (parser recursion): "Between 2020 and 2025: Railways losses amount to Rs 191b", checked by hand; a state railway loss story outside the domain.',
        'INVALID_ARTICLE_EXTRACTION': 'The same railways article.',
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of that article; both discovery surfaces read.',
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
