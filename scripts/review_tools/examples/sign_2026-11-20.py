"""Signed decisions and coverage for Friday 20 November 2026.

Inclusive; Budget kept to the financial domain (forums, reactions and commentary out);
repeats of the 13 to 19 Nov editions and duplicates out; other papers' reports linked.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-11-20/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT13, SENT16, SENT17, SENT19 = 'sent on 13 Nov.', 'sent on 16 Nov.', 'sent on 17 Nov.', 'sent on 19 Nov.'

INCLUDE = {
    # CBSL & Bank Supervisory
    'Central Bank raises key policy rate, SRR': (K, 'CBSL raises the Overnight Policy Rate 25 bp to 9.00% and the SRR by 1 percentage point, citing inflation and credit growth.', None),
    'Central Bank Raises Key Interest Rate': (K, 'Same monetary policy decision.', 'Central Bank raises key policy rate, SRR'),
    'NSB Group delivers Rs. 45.8 b operating profit': (K, 'National Savings Bank group nine-month results.', None),
    'NSB Group delivers Rs. 45.8bn operating profit as lending': (K, 'Same NSB results.', 'NSB Group delivers Rs. 45.8 b operating profit'),
    'NSB Group delivers Rs. 45.8bn operating profit in 9M 2026 as': (K, 'Same NSB results.', 'NSB Group delivers Rs. 45.8 b operating profit'),
    'NSB Group delivers Rs 45.8bn operating profit in 9M 2026': (K, 'Same NSB results.', 'NSB Group delivers Rs. 45.8 b operating profit'),
    'Fitch upgrades 6, affirms 2 Sri Lankan insurers': (K, 'Fitch national insurer financial strength ratings: six upgraded, two affirmed after the scale recalibration.', None),
    'Sanasa Life registration suspended again': (K, 'IRCSL suspends Sanasa Life’s long-term insurance registration until 10 December.', None),
    # Banking sector developments
    'People’s Bank named Sri Lanka’s Best Digital Bank': (B, 'Euromoney award to People’s Bank.', None),
    'Seylan Bank extends financing facilities to Electricity Generation Lanka': (B, 'Seylan Bank financing for a power producer.', None),
    'Seylan Bank partners Play.Book': (B, 'Seylan Bank banking partnership.', None),
    'Nations Trust Bank Unveils ‘A Season Wrapped in Joy’': (B, 'Nations Trust Bank card seasonal offers.', None),
    # Other financial
    'CDB celebrates seven wins at SLIM': (O, 'Finance company sales awards.', None),
    # Markets
    'CSE ends four-session slide': (M, 'Thursday 19 Nov CSE session, ahead of the policy announcement.', None),
    'CSE rebounds as ASPI regains 21,500': (M, 'Same Thursday session.', 'CSE ends four-session slide'),
    'stocks close up 0.66-pct led by banks': (M, 'Same Thursday session.', 'CSE ends four-session slide'),
    'Investor optimism over policy rate helps bourse': (M, 'Same Thursday session.', 'CSE ends four-session slide'),
    'Bond yields pick up on selected tenors': (M, 'Thursday 19 Nov bond session.', None),
    'rupee closes at 332.75/85': (M, 'Thursday 19 Nov rupee close.', None),
    'Listed company dividends up 12.5%': (M, 'CT Smith: listed-company cash dividends up 12.5% to Rs 213 b in 2026.', None),
    'Hosking Partners ups Sri Lanka exposure': (M, 'Foreign fund buys a Rs 1 b block of JAT Holdings.', None),
    'CTC’s pre-tax profit slips': (M, 'Listed-company results.', None),
    'El Niño and food inflation': (M, 'Inflation analysis: El Niño and food prices.', None),
    # Macro
    'Debt repayments 2028': (X, 'Analysts: an IMF follow-up programme would steady 2028 debt repayments.', None),
    'Govt. to evaluate BOI, SDP and Port City tax incentives': (X, 'Review of BOI, SDP and Port City tax incentives (tax expenditure).', None),
    'CEB records Rs 39b loss in 2025': (X, 'State-owned CEB swings to a Rs 38.74 b loss in 2025.', None),
    'Dayasiri queries Govt about CEB': (X, 'Same CEB loss, in Parliament.', 'CEB records Rs 39b loss in 2025'),
    'CEB suffered loss in 2025 due to forecasting model': (X, 'Same CEB loss.', 'CEB records Rs 39b loss in 2025'),
    'Zero FDI, bitumen crunch stall urban and road capex': (X, 'UDA attracts none of its $500 m FDI target; capital spending lags (oversight committee).', None),
    'UDA fails to attract promised $500mn foreign investment': (X, 'Same UDA investment shortfall.', 'Zero FDI, bitumen crunch stall urban and road capex'),
    'COPA approves Rs65.09mn write-off': (X, 'COPA approves a Rs 65.09 m write-off of legacy agriculture department losses.', None),
    'COPA approves Rs. 65.09 mn write-off': (X, 'Same COPA write-off.', 'COPA approves Rs65.09mn write-off'),
}
EXCLUDE = {
    'Sampath hits career-best': 'Cricket; not the bank.',
    'Revised Cinema VAT Proposal': 'Budget sector measure outside the domain.',
    'Manufacturers seek power and tax relief': 'Budget reaction.',
    'SL needs specificity on trade reform, IMF': 'Budget commentary.',
    'Saint abroad, devil at home': 'Budget commentary.',
    'Lacklustre Budget for decisive year': 'Budget commentary.',
    'Indices close in red': 'Wednesday 18 Nov session ' + SENT19,
    'Yields remain anchored at weekly T-bill auction': 'Wednesday 18 Nov T-bill auction ' + SENT19,
    'Anthropic valued': 'Foreign market.',
    'An unprecedented high in foreign remittances': 'Ministerial interview; no new remittance data.',
    'Developing countries’ external debt surges': 'Global report; no Sri Lanka figures.',
    'Govt, UN strengthen co-operation': 'Not financial.',
    '$36 Bn export target unachievable': 'Political remarks.',
    'Only political consensus can secure': 'Political remarks.',
    'Economists to focus on knowledge economy': 'Forum.',
    'SLID and Frankfurt School': 'Training programme promotion.',
    'central bank seeks firm to manage staff competency': 'CBSL staff procurement; administrative.',
    'Development spending fails to attract investors': 'Academic commentary.',
    'Fire at Inland Revenue Department Building': 'Not financial.',
    'test of investment delivery: Fitch': 'Fitch Budget statement ' + SENT19,
    'Economy needs radical reforms': 'Commentary.',
    'GEW Sri Lanka 2026 positions': 'Entrepreneurship event.',
    'marine industry seeks alternative coastal sites': 'Not financial.',
    'Atarah Capital successfully completes': 'Adviser promotion; the Falcon Valley listing ' + SENT19,
    'SLT 3Q shareholder profit jumps 69%': 'SLT results, including the Q3 rise, ' + SENT19,
    'rupee at 332.80/95': 'Intraday rupee quote; the close is included.',
    'Janashakthi Life reports 21% GWP': 'Janashakthi Life premium growth ' + SENT16,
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
ACCEPT = {}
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
