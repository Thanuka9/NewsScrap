"""Signed decisions for Monday 7 December 2026 (covers 4 Dec after its 10:49 send, the weekend and 7 Dec).

Inclusive; Budget kept to the financial domain; repeats of the 3 and 4 Dec editions and duplicates out;
other papers' reports linked. The IMF's 5 Dec press conference and Selected Issues paper carry new
facts (rate-hike advice, structural benchmarks, growth diagnostics); the Board statement, the
post-EFF benefits and the Letter of Intent commitments went out on 4 Dec. Corrected wrong sent
matches: SDB bank's Ideal Motors deal (not Siyapatha's), the IMF's rate-hike advice (not the CCPI
release) and the week's money-market liquidity record (a new reading).
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-12-07/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT4 = 'sent on 4 Dec.'
SENT3 = 'sent on 3 Dec.'
RATE = 'IMF backs CBSL rate hike'
JXG = 'JXG secures double-notch upgrade to BBB+ investment grade rating from Lanka Rating Agency'
COMBANK = 'ComBank ranked Sri Lanka No. 1'
CSE = 'CSE ends week negatively'
LANKEM = 'Lankem Developments to buy Kotagala control'
WOMEN = 'Women-led businesses explore capital market'
TAX = 'Govt tax revenue rises 15.4% to Rs. 4,655 billion'
COPF = 'CoPF approves supplementary estimate of Rs. 31.8 billion'
EXCISE = 'Vehicle excise duty revenue rises 18% to Rs. 411.1 b'
SURCHARGE = 'Govt. says vehicle import surcharge removal hinges'
TIN = 'Govt. mulls restricting TIN'
PRESSER = 'IMF Mission Chief: Sri Lanka Must Go Beyond Recovery'
DEVARAJAN = 'SL needs zero-cost reforms, fresh IMF program'
VALLIBEL = 'Vallibel Finance powers ahead with exceptional 1H growth'
SPEND = 'targets $250 daily tourist spend'

INCLUDE = {
    # CBSL & Bank Supervisory
    'Defrauded from Matara Co-operative': (K, 'Rs 5 b fraud at the Matara co-operative rural bank association; former chairman remanded.', None),
    'defrauded from Matara Co-operative': (K, 'Rs 5 b fraud at the Matara co-operative rural bank association; former chairman remanded.', None),
    'Banks’ foreign assets rise to $ 6.3 b': (K, 'Banking sector foreign assets at a decade high (CBSL data).', None),
    JXG: (K, 'Janashakthi (JXG) upgraded two notches to BBB+ by LRA (finance-company parent rating).', None),
    'JXG secures double-notch upgrade to BBB+ investment grade rating from LRA': (K, 'Same rating action.', JXG),
    'When prevention fails, leadership and recovery': (K, 'Cyber security summit with the BOC CISO on incident response.', None),
    # Banking sector developments
    'SDB bank partners Ideal Motors': (B, 'SDB bank vehicle-leasing MoU (the system matched it to Siyapatha Finance’s deal with the same dealer, sent 3 Dec).', None),
    'Surge signs Rs. 1 b Forward-Deployed Engineering agreement with HNB': (B, 'HNB technology agreement.', None),
    'SDB bank brings priority banking': (B, 'SDB priority banking for co-operatives.', None),
    'Seylan Bank opens 300th': (B, 'Seylan community library programme.', None),
    'DFCC Bank conducts Customer Capacity Development': (B, 'DFCC programme for migrant workers.', None),
    COMBANK: (B, 'ComBank top of Business Today’s Top Corporates 2026.', None),
    'ComBank retains No. 1 position': (B, 'Same ranking.', COMBANK),
    'Standard Chartered digital banking services hit by outages': (B, 'Standard Chartered suspended services in several markets after new cyber-security measures (operates in Sri Lanka).', None),
    # Other financial
    VALLIBEL: (O, 'Vallibel Finance 1H FY27 results: gross income up 54.8%, profit up 29%.', None),
    'Vallibel Finance powers profit growth': (O, 'Same results.', VALLIBEL),
    'Merchant Bank of Sri Lanka & Finance to raise up to Rs1bn': (O, 'MBSL Rs 1 b debenture issue gets CSE approval (rating sent 13 Nov; the issue is the new step).', None),
    'Allianz Lanka promotes safer school transportation': (O, 'Insurer road-safety programme.', None),
    'HNB FINANCE wins eight SLIM NASCO awards': (O, 'Finance company awards (second look).', None),
    'Glomark partners with Mintpay': (O, 'Buy-now-pay-later at a supermarket chain (second look).', None),
    'First Capital-Bunty Loves Chocolates': (O, 'Investment bank financial-literacy book.', None),
    # Markets and external
    RATE: (M, 'IMF backs the November rate hike and says CBSL should stay ready to tighten (5 Dec press conference).', None),
    'Backs rate rise; urges CBSL to stay ready to tighten': (M, 'Same IMF advice (the system matched it to the CCPI release).', RATE),
    'central bank must stay ready to hike rates': (M, 'Same IMF advice.', RATE),
    'IMF concerned over Sri Lanka\'s rising inflation': (M, 'Same IMF advice.', RATE),
    'CBSL steps up dollar buying to $ 336 m': (M, 'CBSL bought $336 m in November, most since August.', None),
    'Private borrowing nearly halves in Oct.': (M, 'October private credit growth slows a fifth month.', None),
    'Dividends paid abroad rise 12%': (M, 'Primary income outflows January-October (second look).', None),
    'cash buffer to block primary dealer rate hikes': (M, 'PDMO rejected T-bill bids to stop dealers pushing rates up after the hike (second look).', None),
    'Money market liquidity extends record-breaking run': (M, 'Week to 4 Dec: liquidity at a new high of Rs 487.62 b (Rs 472.44 b a week earlier, sent 30 Nov); new reading.', None),
    'Modest selling seen across mid-tenures': (M, 'Friday 4 Dec bond session (second look).', None),
    'rupee at 332.95/333.05': (M, 'Monday rupee quote; it carries Friday’s close.', None),
    CSE: (M, 'Friday 4 Dec CSE close and the week.', None),
    'Week ends in a mixed note': (M, 'Same Friday session.', CSE),
    LANKEM: (M, 'Lankem buys 51.43% of Kotagala Plantations, Rs 2.9 b rights issue (second look).', None),
    'Lankem Developments plans rights issue': (M, 'Same deal.', LANKEM),
    'Lankem Developments to acquire controlling stake': (M, 'Same deal.', LANKEM),
    'Asiri Hospital Holdings sells 17.98%': (M, 'Listed stake sale (second look).', None),
    WOMEN: (M, 'CSE forum on capital-market funding for women-led businesses.', None),
    'women entrepreneurs told: The capital market': (M, 'Same CSE forum.', WOMEN),
    'Fitch says Asia-Pacific Sovereigns outlook': (M, 'Fitch: neutral 2027 outlook for Asia-Pacific sovereigns (second look).', None),
    'Inflation to ease by second half of 2027': (M, 'Deputy Finance Minister: inflation back to 5% by 2H 2027.', None),
    '2.2-pct inflation spike': (M, 'Minister: West Asia energy shock explains 2.2 points of the 9.4% inflation.', None),
    'Govt. raises only Rs. 6 b at T-bill auction': None,  # decided below (repeat)
    'Inflation curbs festive spending': (M, 'Inflation and holiday spending.', None),
    'projects 2.4 m tourist arrivals': (M, 'Tourism projection for 2026 misses the 2.5 m target.', None),
    SPEND: (M, 'Target to raise daily tourist spend from $148 to $250 by 2030 (second look).', None),
    # Macro and fiscal
    TAX: (X, 'Fiscal Review: tax revenue Rs 4,655 b in 10 months, up 15.4%.', None),
    'Govt tax revenue rises 15.4% in 10M 2026': (X, 'Same Fiscal Review figures.', TAX),
    EXCISE: (X, 'Fiscal Review: vehicle excise revenue Rs 411.1 b, up 18% (second look).', None),
    'Vehicle excise revenue rises 18% to Rs. 411.1 billion': (X, 'Same figures.', EXCISE),
    'vehicle excise duties in first 10 months': (X, 'Same figures.', EXCISE),
    'SL earns over Rs 410 b in vehicle excise': (X, 'Same figures.', EXCISE),
    SURCHARGE: (X, 'Deputy Finance Minister stops short of confirming the vehicle surcharge goes by 31 Dec as pledged to the IMF.', None),
    'Vehicle importers await decision on 50% duty surcharge': (X, 'Importers on the same surcharge decision.', SURCHARGE),
    'Vehicle prices could decline if 50% import duty surcharge': (X, 'Same importers’ briefing.', SURCHARGE),
    TIN: (X, 'TIN and tax-return filing to be limited to income taxpayers.', None),
    'clarify TIN rules so only taxpayers file returns': (X, 'Same statement.', TIN),
    'Rising loan repayments, tax burdens and household expenses': (X, 'Same Parliament exchange (TIN, fuel relief, vehicle taxes).', TIN),
    'No IMF conditions on relief for fuel, electricity': (X, 'Minister: IMF does not bar fuel and electricity relief; fuel price cut considered for January.', None),
    'non-borrowing IMF monitoring after March': (X, 'Government plans a non-borrowing IMF arrangement after the EFF ends in March.', None),
    '15 takeaways from IMF’s Selected Issues paper': (X, 'IMF Selected Issues: Aswesuma, digital ID, LANKAQR (new document; the export and digital-economy points sent 4 Dec).', None),
    'Bolder reforms could push growth past 5%: IMF': (X, 'IMF growth diagnostics: reforms could add 1.4 points a year.', None),
    'Five reform benchmarks missed ahead of final IMF review': (X, '12 of 17 structural benchmarks met; five missed (new figure).', None),
    PRESSER: (X, 'IMF mission chief: move from stability to investment and jobs (5 Dec press conference).', None),
    'IMF pins hope on macroeconomic stability': (X, 'Same press conference.', PRESSER),
    'End Broad Energy Subsidies': (X, 'Same press conference: targeted, not broad, energy support.', PRESSER),
    'property tax to build 75,000-home valuation database': (X, 'Property tax and VAT threshold changes postponed (IMF staff report detail).', None),
    DEVARAJAN: (X, 'Prof. Devarajan (ex-World Bank) on zero-cost reforms and a fresh IMF programme.', None),
    'irresistible temptation': (X, 'Same lecture: backs the rate hike, warns against subsidies.', DEVARAJAN),
    'cut taxes, amend Central Bank Act': (X, 'Ravi Karunanayake on taxes and the Central Bank Act.', None),
    COPF: (X, 'CoPF approves Rs 31.8 b supplementary estimate.', None),
    'CoPF approves Rs 31.8 b for development projects': (X, 'Same approval.', COPF),
    'Transport Ministry spends just 51%': (X, 'Same ministry before the CoPF: 51% of its 2026 allocation spent.', COPF),
    'Restructuring: CEB unbundled': (X, 'CEB unbundling and pending market reforms.', None),
}
INCLUDE = {k: v for k, v in INCLUDE.items() if v}
EXCLUDE = {
    # Repeats of sent editions
    'Govt. raises only Rs. 6 b at T-bill auction': 'Wednesday 2 Dec T-bill auction, ' + SENT3 + ' (extra sale sent 4 Dec).',
    'Indices close in green': 'Thursday 3 Dec session, ' + SENT4,
    'Seventh Review concludes, unlocking $ 340 m': 'IMF Board approval, sent 3 and 4 Dec.',
    'Article IV consultation with Sri Lanka': 'Same IMF Board press release, ' + SENT4,
    'IMF urges Sri Lanka to tighten fiscal discipline': 'Same IMF Board statement, ' + SENT4,
    'Insurance Policy” and faster reforms': 'Coomaraswamy podcast, ' + SENT4,
    'IMF sets out case for follow-up programme': 'Post-EFF programme benefits, ' + SENT4,
    'Another IMF Programme for Sri Lanka': 'Post-EFF programme benefits, ' + SENT4,
    'nine key commitments to the IMF': 'Letter of Intent commitments, ' + SENT4,
    'Economic gains cushioned impact of Middle East conflict': 'Letter of Intent, ' + SENT4,
    '11 consecutive quarters of growth': 'Government response to the review, ' + SENT4,
    'Agriculture: ADB approves $ 102.5 m': 'ADB package, ' + SENT4,
    'National poverty line rises in October': 'October poverty line, ' + SENT4,
    'Highest-Ever November Tourist Arrivals': 'November arrivals sent on 2 Dec.',
    'Siyapatha Finance opens new Kottawa branch': 'Kottawa branch, ' + SENT3,
    'DASL-Union Assurance light up Lotus Tower': 'World Diabetes Day activity; Union Assurance’s sent 26 Nov.',
    'CSE enters Dec. amid subdued trading': 'Sunday recap of sessions already reported.',
    'stocks close down 0.18-pct': 'Same Friday session; its S&P SL20 figure (+0.21%, 12.6 points) differs from Daily FT and Daily Mirror (+1 point).',
    'rupee closes at 332.95/333.10': 'Friday close; carried in Monday’s quote.',
    'rupee at 332.85/95': 'Friday intraday quote.',
    # Opinion, commentary and Budget commentary
    'A prudent move': 'Editorial.',
    'Vehicle import surcharge and IMF’s wisdom': 'Editorial.',
    'BOP emergency argument no longer holds': 'Analysis of the surcharge story included today.',
    'you might as well let IMF': 'Opposition MP interview (commentary).',
    'Beyond tax compliance': 'Opinion.',
    'Enabling growth without busting the budget': 'Opinion.',
    'HIES: Fall in real incomes highlights budget tax gap': 'Budget commentary.',
    'Budget 2027: Ceylon Chamber secures 24 budget proposals': 'Budget commentary.',
    'An economy is not a static spreadsheet': 'Political interview.',
    'Beyond expressway arithmetic': 'Opinion.',
    'Beyond the 8-night ceiling': 'Opinion on tourism.',
    'Understanding tax obligations': 'Tax administration feature.',
    'RAMIS return filing faster this year': 'Tax administration feature.',
    'Sajith accuses govt. of deepening poverty': 'Political statement.',
    # Not the financial domain
    'billionaires passes 3,000': 'Global wealth report; no Sri Lankan link.',
    'Brent crude oil prices fall': 'World oil price.',
    'Litro': 'LP gas prices.',
    'dried chilli prices': 'Food prices.',
    'Electricity tariff revision proposals': 'Utility tariff process.',
    'NSO says planning in place': 'Power supply.',
    'NSO expects uninterrupted power supply': 'Power supply.',
    'Uninterrupted power supply assured': 'Power supply.',
    'Renewable payment delays sharply reduced': 'Power sector payments.',
    '9% Rise In Electricity Demand': 'Power demand.',
    'Tea sale average falls': 'Tea prices.',
    'investors receive land for Rs': 'Industrial land allocation.',
    'investors receive industrial land': 'Industrial land allocation.',
    'Ceylon Chamber’s Import Section leads dialogue': 'Trade policy forum.',
    'NCCSL to host': 'Export training programme.',
    'Afficacy Growth Lab': 'Marketing partnership.',
    'Kiwi Money partners with Roar AI': 'Personal-finance app’s AI vendor deal; no financial service.',
    'NPC raises procurement approval thresholds': 'Public procurement rules.',
    'raises Cabinet approval, community contract limits': 'Public procurement rules.',
    'standard-gauge plan': 'Railway project.',
    'rubber revival': 'Plantation funding.',
    'bank card theft aboard SriLankan Airlines': 'One traveller’s stolen cards; no bank or fraud scheme.',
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
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'One column page (“Reality of corruption”) returned 71 words; retried once; an opinion column.',
        'INVALID_ARTICLE_EXTRACTION': 'The same short column page.',
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of that column.',
    },
    'Daily News': {
        'UNRESOLVED_FETCH_OR_DISCOVERY': ('Website behind a Cloudflare check; collected from the site-wide RSS feed (its bare address '
                                          'redirected to itself on 7 Dec; fixed). 19 short feed items checked by hand.'),
        'INVALID_ARTICLE_EXTRACTION': ('Short feed items: cartoons, a photo of the day, data notes (exchange rates, coconut prices, CSE '
                                       'statistics), crime, sport, weather, a blood donation camp and the elderly allowance. One is '
                                       'financial: CBSL’s 4 Dec warning on AI-generated fake videos of the Governor (74 words, published '
                                       '12:18 after the 10:49 send); added to the edition by hand and the minimum length fixed.'),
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
