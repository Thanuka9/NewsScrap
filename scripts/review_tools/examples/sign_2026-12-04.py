"""Signed decisions for Friday 4 December 2026 (covers 3 Dec after its 10:15 send, and 4 Dec).

Inclusive; Budget kept to the financial domain; repeats of the 2 and 3 Dec editions and
duplicates out; other papers' reports linked. First day with Ada Derana collected and the
TF-IDF second look in the queue. The IMF staff report and Board statement after the 3 Dec
approval are new facts (missed targets, commitments, post-EFF options), not repeats.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-12-04/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT3 = 'sent on 3 Dec.'
PATHIRANA = 'Arrested Over Money Laundering Allegations'
FTF = 'Speaker Endorses the Prevention of Foreign Terrorist Fighters Bill'
CYBER = 'China to help Sri Lanka strengthen cybercrime'
SAMPATH = 'Sampath Bank renews support'
CSE = 'CSE extends gains into second session'
COOMARASWAMY = 'Recent inflation above 8-pct driven by supply shocks'
IMFBOARD = 'IMF looks to strong finish'
MISSED = '$ 2.5 m Treasury fraud, vehicle duty surcharge'
VEHICLE = 'scrap extra vehicle import duty by end-2026'
GOVT = 'Govt. says IMF review shows economy stable'
FTA = 'Govt. revives FTA push'

INCLUDE = {
    # CBSL & Bank Supervisory: financial crime, AML and NBFI capital
    'Janashakthi rules out IPO funds for finance arm': (K, 'Janashakthi will not use IPO funds for its finance arm despite thin capital buffers (follow-up to 27 Nov).', None),
    PATHIRANA: (K, 'Former MP arrested by the CID over money laundering allegations.', None),
    'CID arrests former MP Buddhika Pathirana': (K, 'Same arrest.', PATHIRANA),
    'CID freezes property allegedly purchased using criminal proceeds': (K, 'CID freezes property bought with criminal proceeds (asset recovery).', None),
    FTF: (K, 'Prevention of Foreign Terrorist Fighters Act certified (counter-terrorism financing law).', None),
    'Foreign Terrorist Fighters Bill becomes law': (K, 'Same law.', FTF),
    'Rs. 2 million investment fraud': (K, 'Arrest over an investment fraud.', None),
    CYBER: (K, 'China to help Sri Lanka investigate cybercrime and online scams.', None),
    'Seeks Chinese Technology to Tackle Cybercrime': (K, 'Same cooperation.', CYBER),
    # Banking sector developments
    'HNB partners United Motors': (B, 'HNB vehicle-leasing partnership (the system had matched it to HNB’s concert sponsorship).', None),
    'Bank of Ceylon secures prestigious honours': (B, 'BOC sustainability awards (second look).', None),
    'SLID, Union Bank and ACCA unite': (B, 'Union Bank charity concert partnership.', None),
    'DFCC Bank empowers entrepreneurs in Horana': (B, 'DFCC entrepreneur programme.', None),
    SAMPATH: (B, 'Sampath Bank senior citizens programme.', None),
    'Sampath Bank strengthens national efforts to safeguard': (B, 'Same programme.', SAMPATH),
    'ComBank rewards 150 winners': (B, 'ComBank children’s art competition.', None),
    # Other financial
    'Asia Asset Finance to raise up to Rs. 5 b': (O, 'Finance company debenture issue.', None),
    'Fintrex Finance appoints Dinithi Ratnayake': (O, 'Finance company board appointment.', None),
    'Ceylinco Life donates 90th classroom': (O, 'Insurer community programme.', None),
    # Markets and external
    CSE: (M, 'Wednesday 3 Dec CSE close after the IMF approval.', None),
    'CSE extends recovery as foreign buying returns': (M, 'Same session (same index figures).', CSE),
    'Bond yields hold broadly steady': (M, 'Bond market.', None),
    'sells extra Rs37.8bn Treasury bills': (M, 'Rs 37.8 b more T-bills sold after the auction (second look).', None),
    'Tourism earnings rise 3.5%': (M, 'October tourism earnings $192.7 m.', None),
    'TAL Lanka Hotels’ Rs.1.87bn rights issue': (M, 'Rights issue oversubscribed.', None),
    'Browns Investments to buy tea businesses': (M, 'Listed company buys tea businesses abroad for $15 m.', None),
    COOMARASWAMY: (M, 'Ex-Governor Coomaraswamy: inflation above 8% is from supply shocks beyond rate policy; IMF successor as insurance.', None),
    'Coomaraswamy urges SL to guard macro gains': (M, 'Same Central Bank podcast (second look).', COOMARASWAMY),
    'Sri Lanka needs IMF “Insurance Policy”': (M, 'Same Central Bank podcast.', COOMARASWAMY),
    # Macro
    IMFBOARD: (X, 'IMF Board statement on the seventh review (follow-up with new content to the 3 Dec approval).', None),
    'What Did the IMF Executive Board Say': (X, 'Same Board statement.', IMFBOARD),
    'Geopolitical tensions could cloud Sri Lanka’s growth prospects': (X, 'Same Board statement.', IMFBOARD),
    'targeted relief for low-income families: IMF': (X, 'Same Board statement.', IMFBOARD),
    MISSED: (X, 'IMF staff report: missed EFF commitments ($2.5 m Treasury fraud, fuel subsidies, reserves).', None),
    'no fuel price cuts while subsidies remain': (X, 'Same staff report: no fuel subsidies in 2027.', MISSED),
    'No intention to introduce fuel subsidies in 2027': (X, 'Same staff report.', MISSED),
    VEHICLE: (X, 'Extra vehicle import surcharge to go by end-2026 (IMF staff report).', None),
    'remove additional vehicle import tax by year-end': (X, 'Same commitment.', VEHICLE),
    'IMF outlines three potential benefits of post-EFF': (X, 'IMF mission chief on what a post-EFF programme could offer.', None),
    GOVT: (X, 'Government response: economy stable, will meet the missed reserves target.', None),
    'IMF Approval a Validation of Government': (X, 'Same response.', GOVT),
    'left $10bn in annual exports untapped': (X, 'IMF: high tariffs leave $10 b of annual exports untapped.', None),
    '$15bn digital economy goal hinges': (X, 'IMF: digital economy goal depends on delayed ID and data systems.', None),
    '102.5': (X, 'ADB Board approves the $102.5 m agriculture package (Cabinet approval sent on 2 Dec; new step and figure).', None),
    'poverty line rises to Rs. 17,814': (X, 'Official poverty line rises to Rs 17,814 in October.', None),
    FTA: (X, 'Trade agreements: India talks by year-end; Thailand FTA from January.', None),
    'implement Thailand FTA in January': (X, 'Same trade agenda.', FTA),
    'Rs.98 Bn on two occasions to provide fuel relief': (X, 'Fuel relief cost Rs 98 b (second look).', None),
    'Rs. 174 Bn boost to propel SMEs': (X, 'Rs 174 b SME support package.', None),
}
EXCLUDE = {
    'DFCC Bank offers Rs.2mn in year-end remittance draw': 'DFCC remittance campaign ' + SENT3,
    'rupee closes at 332.90/333.00': 'Same rupee close ' + SENT3,
    'rupee at 332.92/97': 'Intraday quote.',
    'stocks close up 0.25-pct': 'Same Wednesday session; its S&P SL20 figure (+0.81%) differs from the CSE figure in Daily FT and Almas (+0.52%).',
    'Stock market rallies in the wake of IMF': 'Same Wednesday session; S&P SL20 figure differs (see EconomyNext).',
    'Indices close on a mixed note': 'Tuesday 2 Dec session, ' + SENT3,
    'Secondary market concludes a quiet day': 'Tuesday 2 Dec bond session.',
    'India carries record November': 'November arrivals sent on 2 Dec.',
    'Can a person meet basic needs': 'Commentary on the poverty line.',
    'Harsha proposes equal pay structure': 'Public pay; not financial.',
    'COPF presents proposal to standardise salaries': 'Public pay; not financial.',
    'Elderly allowance credited': 'Welfare payment; not financial.',
    'gemstone fraud': 'Gem-trade fraud; not the financial sector.',
    'battery subsidy': 'Energy subsidy; not financial.',
    'Rs. 500,000 payment rule': 'Explainer of the IRD cash rule sent on 25 Nov.',
    'Beyond IMF safety net': 'Opinion.',
    'NCE forum highlights tax issues': 'Industry forum.',
    'Cannot Afford to Lose GSP+': 'Opinion.',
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
        'INVALID_ARTICLE_EXTRACTION': ('Short feed items checked by hand: cartoons, a photo of the day, a blood donation camp, a foreign wire, '
                                       'an airline anniversary, a maritime meeting, an envoy appointment, and data notes (exchange rates, '
                                       'coconut prices, CSE statistics); none a financial story.'),
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of those short items.',
    },
    'Daily Mirror': {
        'INVALID_ARTICLE_EXTRACTION': 'One item: the Business section’s Cartoon of the Day (no text).',
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of the cartoon.',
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
