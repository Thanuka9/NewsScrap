"""Signed decisions and coverage for Monday 23 November 2026.

Inclusive; Budget kept to the financial domain (forums, reactions and commentary out);
repeats of the 16 to 20 Nov editions and duplicates out; other papers' reports linked.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-11-23/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT16, SENT18, SENT19, SENT20 = 'sent on 16 Nov.', 'sent on 18 Nov.', 'sent on 19 Nov.', 'sent on 20 Nov.'

INCLUDE = {
    # CBSL & Bank Supervisory: follow-ups to the 20 Nov rate decision carry new facts
    'inflation projected to reach 9-pct': (K, 'Governor: inflation to reach about 9% by month-end; the hike targets oil spillovers and expectations.', None),
    'Near term inflation in Sri Lanka could hit 9': (K, 'Same inflation outlook.', 'inflation projected to reach 9-pct'),
    'Inflation likely to exceed 9%': (K, 'Same inflation outlook.', 'inflation projected to reach 9-pct'),
    'inflation to surge above 9%': (K, 'Same inflation outlook.', 'inflation projected to reach 9-pct'),
    'Higher Inflation for Longer': (K, 'Same inflation outlook.', 'inflation projected to reach 9-pct'),
    'Prolonged conflict hits inflation': (K, 'Same inflation outlook.', 'inflation projected to reach 9-pct'),
    'rate hike aimed at curbing oil spillovers': (K, 'Same inflation outlook.', 'inflation projected to reach 9-pct'),
    'CBSL defends raising key rates': (K, 'CBSL on the hike: economy near potential, private credit growth 21.8%, no credit or growth target; SRR rise absorbs Rs 150 b.', None),
    'CBSL sees economy near potential': (K, 'Same CBSL explanation.', 'CBSL defends raising key rates'),
    'Private credit growth cools to 21.8%': (K, 'Same CBSL explanation.', 'CBSL defends raising key rates'),
    'has no credit target': (K, 'Same CBSL explanation.', 'CBSL defends raising key rates'),
    'does not target specific growth': (K, 'Same CBSL explanation.', 'CBSL defends raising key rates'),
    'raises reserve ratio to 3-pct to absorb Rs150bn': (K, 'Same CBSL explanation.', 'CBSL defends raising key rates'),
    'CBSL springs rate surprise': (K, 'Same CBSL explanation.', 'CBSL defends raising key rates'),
    'marketable bonds next year to mop up liquidity': (K, 'CBSL to receive marketable Treasury bonds in 2027 to absorb liquidity.', None),
    '70-pct gold loan cap': (K, 'CBSL: the 70% loan-to-value cap on gold loans limits risk as pawning grows.', None),
    'CBSL tightens checks on $ 50,000 import advances': (K, 'CBSL, banks and Customs tighten checks on $50,000 import advances after abuse.', None),
    '$50,000 import advance loophole': (K, 'Same import-advance rule.', 'CBSL tightens checks on $ 50,000 import advances'),
    'account freezes stopped plantation payouts': (K, 'Governor rejects claims that frozen illegal-deposit accounts stopped plantation payments.', None),
    'LankaPay reports security incident': (K, 'LankaPay: security incident at the LankaSign registration portal may have exposed personal data.', None),
    'Two Financial Firm Directors Arrested': (K, 'CID arrests two directors of financial firms over a Rs 4 b investment fraud.', None),
    'Former Matara Cooperative Chairman': (K, 'Police suspend use of more properties of the former Matara cooperative chairman (financial crime).', None),
    'Fitch assigns Asia Asset Finance’s Rs2bn': (K, 'Fitch rates Asia Asset Finance’s Rs 2 b and Rs 3 b debentures (NBFI).', None),
    'Fitch assigns Asia Asset Finance’s Rs3bn': (K, 'Same Asia Asset Finance ratings.', 'Fitch assigns Asia Asset Finance’s Rs2bn'),
    # Banking sector developments
    'ComBank launches ‘Transact More': (B, 'Commercial Bank card and digital transaction campaign.', None),
    'ComBank’s ‘Transact More': (B, 'Same ComBank campaign.', 'ComBank launches ‘Transact More'),
    'BOC opens new CRM at Madhu': (B, 'Bank of Ceylon cash recycler at Madhu Shrine.', None),
    'BOC opens new CRM machine at Madhu': (B, 'Same BOC CRM.', 'BOC opens new CRM at Madhu'),
    'Bank of Ceylon opens CRM Machine at Madhu': (B, 'Same BOC CRM.', 'BOC opens new CRM at Madhu'),
    'Union Bank takes to the road': (B, 'Union Bank brand campaign.', None),
    'Cargills Bank-Mastercard introduce': (B, 'Cargills Bank and Mastercard ocean-plastic debit card.', None),
    # Other financial
    'CRIB expands credit information ecosystem': (O, 'Credit Information Bureau widens its credit data coverage.', None),
    'EPF changes and labour reforms': (O, 'Proposed EPF changes and union concerns over retirement savings.', None),
    'Asia Asset Finance redefines employee experience': (O, 'Finance company HR programme.', None),
    'Digital microlenders run riot': (O, 'Think tank: digital microlenders operate in a regulatory black hole.', None),
    'Digital microlending in ‘regulatory black hole’': (O, 'Same microlending study.', 'Digital microlenders run riot'),
    # Markets and external
    'stocks close down 0.80-pct after rate hike': (M, 'Friday 20 Nov CSE session after the rate hike.', None),
    'Investment fervour dips': (M, 'Same Friday session.', 'stocks close down 0.80-pct after rate hike'),
    'CSE down 3% during week': (M, 'CSE week to 20 Nov: down 3%; Rs 184 b lost in three days.', None),
    'Week ends in red': (M, 'Same week.', 'CSE down 3% during week'),
    'Colombo stocks lose Rs. 184 b': (M, 'Same week.', 'CSE down 3% during week'),
    'Secondary Bond market yields close higher': (M, 'Friday 20 Nov bond session after the hike.', None),
    'rupee closes at 332.60/65': (M, 'Friday 20 Nov rupee close.', None),
    'Rupee depreciated by 6.9%': (M, 'CBSL weekly indicators: rupee down 6.9% against the dollar in 2026.', None),
    'sells extra Rs1.7bn Treasury bills': (M, 'Extra Treasury bill sale after the weekly auction.', None),
    'Esna Holdings acquires controlling 60% stake': (M, 'Takeover of listed Paragon Ceylon.', None),
    'welcomes two-millionth tourist': (M, 'Two millionth tourist arrival of 2026 (follow-up to 19 Nov "close to 2 million").', None),
    'Welcomes 2 Millionth Tourist': (M, 'Same two-millionth arrival.', 'welcomes two-millionth tourist'),
    'Lanka welcomes two-millionth tourist': (M, 'Same two-millionth arrival.', 'welcomes two-millionth tourist'),
    'Why revenue dip amidst rising tourist arrivals': (M, 'Tourism earnings analysis.', None),
    # Macro
    'IMF’s seventh review of SL’s EFF scheduled': (X, 'IMF Board to take up the seventh EFF review on 2 December; CBSL expects the tranche (about $345 m) before year-end.', None),
    'IMF tranche expected before year-end': (X, 'Same IMF review.', 'IMF’s seventh review of SL’s EFF scheduled'),
    'IMF Board to Take Up Sri Lanka’s 7th Review': (X, 'Same IMF review.', 'IMF’s seventh review of SL’s EFF scheduled'),
    'IMF\'s seventh programme review on 2 Dec': (X, 'Same IMF review.', 'IMF’s seventh review of SL’s EFF scheduled'),
    'exit IMF program with debt overhang intact': (X, 'Economist on debt overhang at the end of the IMF programme.', None),
    'avoid global market borrowing till 2032': (X, 'Verité: no need for international market borrowing until 2032.', None),
    'cancels Sinopec deal': (X, 'Government cancels the $3.7 b Sinopec Hambantota refinery (follow-up to 16 Nov).', None),
    'Mega projects spend just 15%': (X, 'Mega projects spent 15% of Rs 632 b by mid-year.', None),
    'Foreign-funded mega projects lag': (X, 'Same capital spending review.', 'Mega projects spend just 15%'),
    'Second Reading of 2027 Budget Passed': (X, 'Budget 2027 passes its second reading by 97 votes.', None),
    '2027 Budget second reading passed': (X, 'Same second reading.', 'Second Reading of 2027 Budget Passed'),
    'Over Rs. 1 Bn spent on 72 abandoned school projects': (X, 'COPA: over Rs 1 b spent on 72 abandoned school projects.', None),
    'Rs. 1.6 Billion Spent on 72 Incomplete': (X, 'Same COPA finding.', 'Over Rs. 1 Bn spent on 72 abandoned school projects'),
    'Port City grants rule-based incentives': (X, 'Port City Economic Commission on its incentive framework (follow-up to the 20 Nov tax-incentive review).', None),
    'Illicit cigarettes cost Rs. 29.5 b': (X, 'Oxford Economics: Rs 29.5 b of tax lost to illicit cigarettes in 2025.', None),
    'IRD moves to address technical issues in RAMIS': (X, 'IRD tax system (RAMIS) problems.', None),
    'Rewriting the rules of PPPs': (X, 'The 2026 PPP Bill explained.', None),
    'Bank Account Disclosures for Aswesuma': (X, 'Aswesuma recipients must disclose bank accounts.', None),
}
EXCLUDE = {
    'Budget 2027 targets capital market reform': 'Pre-Budget preview (says the Budget will be presented on 12 November).',
    'Fitch upgrades Sri Lanka Insurance Corporation General': 'Fitch insurer upgrades ' + SENT20,
    'Co-operative Insurance Company PLC secures Fitch': 'Fitch insurer upgrades ' + SENT20,
    'NSB channels Rs. 32 billion': 'NSB nine-month results ' + SENT20,
    'JXG Swings to Rs. 1.5 Billion Loss': 'Janashakthi PLC results ' + SENT18,
    'Atarah Capital successfully completes': 'Adviser promotion; the Falcon Valley listing ' + SENT19,
    'CBSL increases OPR by 25 basis points': 'Rate decision ' + SENT20,
    'Rate hike buys time, not growth': 'Commentary.',
    'Indices close in green': 'Thursday 19 Nov session ' + SENT20,
    'wait-and-see stance ahead of policy decision': 'Thursday 19 Nov session ' + SENT20,
    'rupee at 332.75/85': 'Intraday rupee quote; the close is included.',
    'SriLankan Airlines: Flying high': 'Commentary; SriLankan restructuring ' + SENT19,
    'NPP only government to conclude IMF programme': 'Political remarks.',
    'Fuel price hikes: Pressures on SL’s school transport': 'Not financial.',
    '2027 Budget: Opportunities, challenges': 'Budget commentary.',
    'CA Sri Lanka brings together leading experts': 'Budget forum.',
    'Deloitte Sri Lanka examines Budget 2027': 'Budget forum.',
    'Thinking about the budget': 'Budget commentary.',
    'enhanced capital allowance': 'Budget commentary.',
    'Electricity tariffs in Sri Lanka': 'Commentary.',
    'SLID and Frankfurt School': 'Training programme promotion.',
    'NSBM featured in ACU report': 'Education financing; not financial sector.',
    'CCI re-elects Manilal Fernando': 'Chamber election.',
    'Construction Support Centre launched': 'Not financial.',
    'Gold prices decline': 'Retail gold prices.',
    'Parliament approves Special Spending Unit budgets': 'Budget committee stage.',
    'natural capital accounting': 'Not financial.',
    'National Balance Sheet': 'Commentary.',
    'Tax maze, Customs delays': 'Vehicle importers’ complaints.',
    'tax system must become a tool for transformation': 'Interview commentary.',
    'National Single Window for Trade': 'Trade facilitation; not financial.',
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
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'Website behind a Cloudflare check; collected from the site-wide RSS feed, read to the window start (25 pages).',
        'INVALID_ARTICLE_EXTRACTION': 'Short feed items: three cartoons, sport, world and local briefs (Thai Deputy PM, FBI talks, Rotumba Amila, oil spill, DMT website, '
                                      'Iranian art show, dhamma talk, 6G, BYD); the Rs 4 bn investment-fraud arrest is collected in full from NewsFirst.',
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
