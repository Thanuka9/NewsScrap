"""Signed decisions and coverage for Wednesday 18 November 2026.

Inclusive; Budget kept to the financial domain (forums, reactions and commentary out);
repeats of the 13, 16 and 17 Nov editions and duplicates out; other papers' reports linked.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-11-18/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT13, SENT16, SENT17 = 'sent on 13 Nov.', 'sent on 16 Nov.', 'sent on 17 Nov.'

INCLUDE = {
    # CBSL & Bank Supervisory (proceeds of crime, as the 16 Nov Boralesgamuwa freeze)
    'Mansion Linked to Drug Trafficker': (K, 'Illegal Assets Investigation Division freezes a Rs 50 m Tangalle house (Proceeds of Crime).', None),
    # Banking sector developments
    'Payable CEO named': (B, 'Payments aggregator CEO named FinTech Leader of the Year.', None),
    'SDB bank leads': (B, 'SDB bank two- and three-wheeler leasing at the Colombo Motor Show.', None),
    'BOC Connect expands banking access': (B, 'Bank of Ceylon opens a BOC Connect centre.', None),
    'Ministry of Justice partner': (B, "People's Bank digital payment gateway for court payments.", None),
    'SampathCards makes festive season': (B, 'Sampath Bank card seasonal offers.', None),
    'Can the financial sector turn policy ambitions': (B, 'Budget 2027: banks to mobilise Rs 174 b of concessionary lending; financial-sector analysis.', None),
    # Other financial
    'LOLC Life Assurance recognises': (O, 'Life insurer sales recognition.', None),
    'GIPA Award Ceremony': (O, 'Sri Lanka Insurance General and PVI Insurance sales awards.', None),
    'Virtual Motor Claim Office': (O, 'Sri Lanka Insurance General launches a virtual motor claim office.', None),
    'Janashakthi PLC posts Rs662mn': (O, 'Janashakthi PLC (financial services group) September quarter loss, 1H revenue Rs 13 b.', None),
    'JXG reports LKR 13': (O, 'Same Janashakthi PLC results.', 'Janashakthi PLC posts Rs662mn'),
    # Markets
    'CSE ends down 0.14%': (M, 'Tuesday 17 Nov CSE session (ASPI 21,701.07, down 31.30 points).', None),
    'stocks slide 0.27-pct': (M, 'Same Tuesday session; Daily FT figures lead (consistent with the opening level and the Monday close).', 'CSE ends down 0.14%'),
    'Indecisiveness': (M, 'Same Tuesday session.', 'CSE ends down 0.14%'),
    'Bond yields consolidate': (M, 'Tuesday 17 Nov bond session.', None),
    'rupee closes at 332.70/80': (M, 'Tuesday 17 Nov rupee close and bond yields.', None),
    'penalizes Laugfs Gas': (M, 'CSE penalises Laugfs Gas PLC for a late annual report (listing rules).', None),
    'Ranjit Page sheds more stake': (M, 'Rs 4.45 b sale of Cargills Ceylon shares disclosed to the CSE.', None),
    # Macro
    'IRD surpasses 2026 revenue target': (X, 'IRD exceeds the 2026 revenue target: Rs 2,441.9 b by 16 Nov.', None),
    'IRD surpasses 2026 annual tax target': (X, 'Same IRD revenue milestone.', 'IRD surpasses 2026 revenue target'),
    'Hits Tax Revenue Target': (X, 'Same IRD revenue milestone.', 'IRD surpasses 2026 revenue target'),
    'Indirect taxes back at 78%': (X, 'KPMG: indirect taxes 78% of tax revenue (new analysis, not the 17 Nov tax-expenditure story).', None),
    'National Debate Need for another IMF': (X, 'Debt service and the IMF programme question.', None),
    'Prime Melwa': (X, 'Port City strategic enterprise status (tax incentives) to Parliament.', None),
    'Rs.500bn worth projects': (X, 'Cabinet approves Rs 495 b of expressway contracts, funded from tax revenue.', None),
    'two expressways funded entirely by tax revenue': (X, 'Same expressway approvals.', 'Rs.500bn worth projects'),
    'Govt. races to new expressways': (X, 'Same expressway approvals.', 'Rs.500bn worth projects'),
    'Plans to make SriLankan financially sustainable': (X, 'Oversight committee on SriLankan Airlines finances and debt (state-owned enterprise).', None),
    'WB funds Aswesuma expansion': (X, 'World Bank-funded Aswesuma grants raised to Rs 200,000.', None),
    'Aswesuma empowerment grants': (X, 'Same Aswesuma decision.', 'WB funds Aswesuma expansion'),
}
EXCLUDE = {
    'CNCI commends Budget 2027': 'Budget reaction.',
    'fails to address Govt': 'Budget debate remarks.',
    '2027 Budget done, implementation next': 'Budget commentary.',
    '2027 Budget: Navigating': 'Budget commentary.',
    'A saint abroad': 'Budget commentary.',
    'Can new investment promotion agency': 'Commentary; the new investment agency ' + SENT16,
    'CESS cuts aim to boost': 'CESS cut on 800 items ' + SENT13,
    'Cess on 800 imports': 'CESS cut on 800 items ' + SENT13,
    'LAUGFS cuts gas prices': 'Consumer gas prices; not financial.',
    'LAUGFS Slashes Gas Prices': 'Consumer gas prices; not financial.',
    'quarterly earnings slide 24%': 'Amana Bank results ' + SENT17,
    'manufacturing and services sectors show': 'October PMI ' + SENT17,
    'Indices close in red': 'Monday 16 Nov session ' + SENT17,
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
# Available before the 17 Nov send and missed in that review; carried forward.
MISSED_YESTERDAY = ('Plans to make SriLankan financially sustainable',)
for row in rows:
    if row['review_decision'] == 'INCLUDE' and any(k.casefold() in row['headline'].casefold() for k in MISSED_YESTERDAY):
        row.update(carry_forward_reason='CONFIRMED_UNREPORTED_PRIOR_EDITION', prior_report='data/processed/reports/2026-11-17/window_1d/SENT_EDITION.json')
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
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'Website behind a Cloudflare check; collected from the site-wide RSS feed, read to the window start (21 pages).',
        'INVALID_ARTICLE_EXTRACTION': 'Short feed items: two cartoons, photo of the day, the exchange-rate, share-market and coconut-price tables, '
                                      'Grade 6 cut-off marks, envoys, universities, James Bond, British royals, a coast-guard rescue, an Iranian wire item, '
                                      'one untitled entry, and short notes of the LAUGFS gas price cut and the IRD revenue target (both collected in full elsewhere).',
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
