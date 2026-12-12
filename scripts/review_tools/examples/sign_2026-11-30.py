"""Signed decisions for Monday 30 November 2026 (covers Friday 27 Nov after its 10:26 send, the weekend, and today).

Inclusive; Budget kept to the financial domain (forums, reactions and commentary out);
repeats of the 26 and 27 Nov editions and duplicates out; other papers' reports linked.
S&P's sovereign upgrade (27 Nov) is new: the system had matched one report to a microfinance rating.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-11-30/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT20, SENT25, SENT26, SENT27 = 'sent on 20 Nov.', 'sent on 25 Nov.', 'sent on 26 Nov.', 'sent on 27 Nov.'
SP = 'S&P upgrades Sri Lanka, says out of default danger zone'
TBILL = 'Treasury rejects high-rate T-Bills'
FRAUD = 'Suspect arrested over Rs. 1 Mn bank fraud'
CERT = 'Sri Lanka CERT warns of global website'
ECOSUMMIT = 'ComBank brings global and local perspectives to Sri Lanka’s business leaders at Economic Summit'
COOLEST = 'Search for Sri Lanka’s ‘Coolest Projects’'
BOCFLEX = 'Bank of Ceylon introduces BOC Flex Accept'
CBC = 'CBC Finance to raise Rs. 1 b'
STANCHART = 'risk is external, not fiscal'
GLOBALDEBT = 'opportune moment'
IRD = 'Overwhelmed IRD grants two-week grace period'
BUDGET78 = 'Interest and salaries to take 78% of revenue'
CSE = 'stocks close down 0.22-pct'
RUPEE = 'Rupee weakens further against US Dollar'

INCLUDE = {
    # CBSL & Bank Supervisory
    'Don’t squander stability': (K, 'CBSL warns against squandering stability bought at a very high price.', None),
    'RDB posts 47.4% PAT growth': (K, 'Regional Development Bank 9M 2026 profit up 47.4%; assets near Rs 400 b (bank results).', None),
    FRAUD: (K, 'Man arrested for taking Rs 1 m using a fake copy of a private bank’s website (published after the 27 Nov collection).', None),
    'Arrested Over Rs. 1 Million Fake Banking Website': (K, 'Same arrest.', FRAUD),
    'digital economy faces growing trust crisis': (K, 'AI-powered fraud and cyber threats to digital finance.', None),
    'FBI, Russia turn spotlight on SL': (K, 'FBI and Russian prosecutors engage Sri Lanka on cybercrime, financial fraud and asset recovery.', None),
    CERT: (K, 'Sri Lanka CERT warns organisations of a global website supply-chain attack.', None),
    'CERT urges organisations to strengthen website': (K, 'Same CERT warning.', CERT),
    # Banking sector developments
    'Seylan Bank and ADB partner': (B, 'Seylan Bank and ADB trade finance partnership.', None),
    BOCFLEX: (B, 'BOC and Visa payment acceptance for small businesses.', None),
    'BOC & Visa expanding digital payment': (B, 'Same BOC Flex Accept launch.', BOCFLEX),
    ECOSUMMIT: (B, 'Commercial Bank Economic Summit 2026.', None),
    'ComBank brings global and local perspectives to Sri Lanka’s businesses': (B, 'Same summit.', ECOSUMMIT),
    'Commercial Bank brings global, local perspectives': (B, 'Same summit.', ECOSUMMIT),
    COOLEST: (B, 'ComBank sponsors the Coolest Projects youth tech showcase.', None),
    'ComBank powers young Sri Lankan tech talent': (B, 'Same programme.', COOLEST),
    'DFCC Bank recognised among': (B, 'DFCC workplace recognition.', None),
    # Other financial
    CBC: (O, 'CBC Finance Rs 1 b debenture issue.', None),
    'CBC Finance to raise Rs1bn': (O, 'Same debenture issue.', CBC),
    'Softlogic Finance launches SF Connect': (O, 'Finance company digital platform.', None),
    'CAL appoints Sharmali Perera to Board': (O, 'Capital Alliance board appointment.', None),
    # Markets and external
    SP: (M, 'S&P upgrades Sri Lanka to B- from CCC+, stable outlook (27 Nov).', None),
    'S&P upgrades Sri Lanka to ‘B-’': (M, 'Same S&P upgrade.', SP),
    'S&P upgrades Sri Lanka’s sovereign credit rating to B-': (M, 'Same S&P upgrade.', SP),
    'S&P upgrades SL rating': (M, 'Same S&P upgrade.', SP),
    'S&P upgrades Sri Lanka’s sovereign rating': (M, 'Same S&P upgrade.', SP),
    'S&P raises Sri Lanka’s credit rating': (M, 'Same S&P upgrade.', SP),
    'S& P Global upgrades Sri Lanka': (M, 'Same S&P upgrade.', SP),
    'Moves Up a Tier as S& P': (M, 'Same S&P upgrade.', SP),
    'Govt. welcomes S&P upgrade': (M, 'Government response to the S&P upgrade.', SP),
    'Why S&P warns Sri Lanka': (M, 'Explainer of the S&P report.', SP),
    TBILL: (M, 'Treasury explains rejecting all T-bill bids: resisting higher borrowing costs (follow-up with new facts to the 27 Nov item).', None),
    'first time in over eight years': (M, 'Same auction: first full rejection since October 2018.', TBILL),
    'Govt. rejects all bids at Rs. 80 b T-bill': (M, 'Same auction.', TBILL),
    'Money market liquidity hits new all-time high': (M, 'Rupee liquidity at a record.', None),
    GLOBALDEBT: (M, 'Treasury preparing a return to international markets for 2027 foreign financing of about $2 b; timing open.', None),
    'eyes foreign markets after rating upgrades': (M, 'Same Treasury briefing.', GLOBALDEBT),
    STANCHART: (M, 'Standard Chartered: Sri Lanka’s risk is external (oil, West Asia), not fiscal.', None),
    'StanChart flags West Asia risk': (M, 'Same Standard Chartered briefing.', STANCHART),
    'Capital curbs hold back Sri Lankan firms': (M, 'Standard Chartered on capital controls limiting overseas expansion.', None),
    CSE: (M, 'Friday 27 Nov CSE close.', None),
    'CSE tests 21,200': (M, 'Same Friday session (same index figures).', CSE),
    'Week ends in red': (M, 'Same Friday session.', CSE),
    RUPEE: (M, 'Friday 27 Nov CBSL rupee rates.', None),
    'rupee at 332.90/95': (M, 'Same day’s spot quote.', RUPEE),
    'Secondary market trading remains muted': (M, 'Friday bond market.', None),
    'WealthTrust’s public float rises': (M, 'WealthTrust public float rises to 18.81% after the Iconic Trust sale.', None),
    'Laugfs Gas faces trading suspension': (M, 'CSE trading suspension over a late annual report.', None),
    # Macro
    'targets 89 pct debt-to-GDP': (X, 'PDMO: debt-to-GDP to 89% this year, 78% by 2031.', None),
    BUDGET78: (X, 'Interest and salaries to take about 78% of 2027 revenue.', None),
    'Interest, salaries absorb ~75%': (X, 'Same Budget arithmetic.', BUDGET78),
    IRD: (X, 'IRD extends the 2025/26 income tax return deadline to 14 December.', None),
    'IRD extends tax return deadline': (X, 'Same extension.', IRD),
    'December 14 deadline to submit tax returns': (X, 'Same extension.', IRD),
    'extends deadline for tax return filing': (X, 'Same extension.', IRD),
    'Income Tax Return Filing Deadline Extended': (X, 'Same extension.', IRD),
    'IRD grants 14-day grace period': (X, 'Same extension.', IRD),
    'Tax return submission 2025/26': (X, 'Same extension.', IRD),
    'CPC Reduces Petrol 92 Price': (X, 'Petrol 92 price cut by Rs 30 (inflation driver).', None),
}
EXCLUDE = {
    'Indices close in red': 'Thursday 26 Nov session, ' + SENT27,
    'Profit-takings combine with rising oil': 'Friday session; its index fall (58.7 pts) contradicts CSE data (46.67); EconomyNext used.',
    'CSE falls 0.8% during week': 'Weekly roundup; Friday close included.',
    'Lacklustre trading keeps yields': '26 Nov bond session.',
    'Tea export earnings fall 6%': 'October tea exports ' + SENT26,
    'Fitch upgrades Sri Lanka Insurance Corporation General': 'Fitch insurer upgrades ' + SENT20,
    'International Finance Corporation taps HSBC': 'IFC/HSBC rupee facility ' + SENT27,
    'IFC launches first-in-Asia rupee facility': 'IFC/HSBC rupee facility ' + SENT27,
    'World Bank Group backs longer-term rupee': 'IFC/HSBC rupee facility ' + SENT27,
    'Financial assistance from ADB to build strong': 'ADB MSME loan ' + SENT25,
    'Established mini-hydro operator': 'Falcon Valley listing feature; the listing sent on 19 Nov.',
    'risks losing export ground to rivals: ADB': 'ADB forum remarks.',
    'Namal questions spending': 'Political remarks.',
    'President warns against salary protests': 'Public pay; not financial.',
    'expressway revenue exceeds': 'Road revenue; not financial.',
    'Expressways generate': 'Road revenue; not financial.',
    'SLPP questions under-utilised': 'Political remarks.',
    'Budget 2027 opens the way for growth': 'Budget commentary.',
    'window to woo Indian manufacturing': 'Chamber remarks.',
    'AICPA - CIMA Sri Lanka Post Budget Forum': 'Budget forum.',
    'IRD warns of fake notice': 'Fake notice about office hours; not financial.',
    'IRD warns public over fake weekend': 'Fake notice about office hours; not financial.',
    'Grace period extension move pragmatic': 'Opinion on the tax deadline.',
    'single Gross Revenue Tax for gaming': 'Think-tank proposal (left out on 25 Nov too).',
    'Budget tax fix won’t stop offshore': 'Budget commentary.',
    'From tourist arrivals to tourist value': 'Opinion.',
    'Sri Lanka India Society holds Economic Forum': 'Forum remarks.',
    'New opportunities for Sri Lanka with India': 'Forum remarks on trade.',
    'Has the abolition of SVAT': 'Opinion column.',
    'Inflation, growth and Central Bank independence': 'Opinion column.',
    'The EPF belongs to its members': 'Editorial.',
    'Digital Trust Alliance launches open dashboard': 'Budget tracking dashboard; not financial.',
    'Green groups flag': 'Environmental campaign on ADB lending; not financial.',
    'Indian police dismantle international cyber fraud': 'Foreign police action; no Sri Lankan link.',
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
        'INVALID_ARTICLE_EXTRACTION': ('Fourteen short feed items checked by hand: cartoons, foreign wires (Afghanistan blast, US Air Force hack, '
                                       'ECB president, oil prices), a bus notice, a tuition ban, a GMOA strike, rainfall, Maldives and Russia '
                                       'MoUs and a chess event; none financial.'),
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
