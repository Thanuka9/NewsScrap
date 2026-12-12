"""Signed decisions for Friday 27 November 2026 (covers 26 Nov after its 10:39 send, and 27 Nov).

Inclusive; Budget kept to the financial domain (forums, reactions and commentary out);
repeats of the 25 and 26 Nov editions and duplicates out; other papers' reports linked.
No publisher coverage issues were raised today.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-11-27/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT25, SENT26 = 'sent on 25 Nov.', 'sent on 26 Nov.'
JANASHAKTHI = 'Janashakthi restates pre-IPO profit'
TBILL = 'rejects all bids at Treasury bill auction'
WB = 'World Bank Group expands local currency'
LOLC = 'LOLC Finance expands branch network'

INCLUDE = {
    # CBSL & Bank Supervisory
    'Public consultation converges on 4-5% inflation target': (K, 'CBSL inflation-target review: public consultation clusters around 4-5%; officials to Parliament’s CoPF.', None),
    JANASHAKTHI: (K, 'Janashakthi restates FY25 group profit 10.5% lower; finance arm’s capital ratios had breached CBSL minimums.', None),
    'Janashakthi Finance meets central bank capital': (K, 'Same finance arm: now compliant, Tier I 8.60% on 15 Nov (summary combines both).', JANASHAKTHI),
    'BOC Rings the Bell': (K, 'BOC Rs 30 b Basel III debenture listed: the largest listed debenture issue (follow-up with new figures to the 25 Nov item).', None),
    # Banking sector developments
    'Amana Bank introduces ‘FinFit’': (B, 'Amana Bank financial wellness programme.', None),
    'HNB returns as partner of Soul Sounds': (B, 'HNB event sponsorship.', None),
    'Seylan Tikiri unveils revamped gift scheme': (B, 'Seylan children’s savings gift scheme.', None),
    'SDB Bank expands dairy farmer financing': (B, 'SDB bank agri value-chain lending to dairy farmers.', None),
    'Commercial Bank of Ceylon Presents Sri Lanka Sustainability Summit': (B, 'Commercial Bank sustainability summit.', None),
    'APAC banks’ resilient fundamentals': (B, 'Fitch neutral 2027 outlook for APAC banks.', None),
    # Other financial
    'Janashakthi Life declares LKR 5.4': (O, 'Janashakthi Insurance Rs 5.4 b interim dividend.', None),
    LOLC: (O, 'LOLC Finance branch expansion.', None),
    'LOLC Finance expands branch network islandwide': (O, 'Same branch expansion.', LOLC),
    # Markets and external
    TBILL: (M, 'PDMO rejects all bids at the 25 Nov T-bill auction after the rate hike.', None),
    'rejects all bids at T-bill auction': (M, 'Same auction.', TBILL),
    'Sri Lanka stocks close down 0.33-pct': (M, 'Thursday 26 Nov CSE close.', None),
    'rupee closes at 332.80/333.10': (M, '26 Nov rupee close.', None),
    'Senthilverl ups holding in JF Packaging': (M, 'Rs 319 m share purchase lifts stake to 13.28%.', None),
    # Macro
    WB: (X, 'World Bank/IFC six-year rupee borrowing line with HSBC Sri Lanka, a first in Asia.', None),
    'expands local currency financing in Asia with first-ever': (X, 'Same facility.', WB),
    'WB backs Sri Lanka’s renewable energy push': (X, 'Same facility.', WB),
    'Top 36-pct PAYE tax threshold': (X, 'President: top 36% PAYE band to start above Rs 500,000.', None),
    'VAT, SSCL reliefs cost Rs. 636 b': (X, 'Tax expenditure: VAT and SSCL reliefs cost Rs 636 b in 2025.', None),
    'Customs duty reliefs cost Rs. 144 b': (X, 'Tax expenditure: customs duty reliefs Rs 144 b in 2025.', None),
}
EXCLUDE = {
    'Wins for SLIM, Emar Pharma, Commercial Bank': 'T20 league round naming company teams; not financial.',
    'Indices close in green': 'Daily Mirror report of the 25 Nov session, ' + SENT26,
    'Late market pick-up spurred by Janashakthi': '26 Nov session: its index move (up 70.9) contradicts CSE data (down 70.93); EconomyNext report used.',
    'stocks dip 0.13-pct': 'Intraday; the close is included.',
    'rupee weakens to 332.90/333.10': 'Intraday quote; the close is included.',
    'Muted trading continues to appear in secondary market': '25 Nov bond session, ' + SENT26,
    'October exports jump 11.6%': 'Same October export figures ' + SENT26,
    'electronics, spices export help cushion': 'Same EDB export release ' + SENT26,
    'Total exports reach $15.28 bln': 'Same export figures ' + SENT26,
    'Approves $30m OPEC Fund Loan': 'OPEC Fund loan ' + SENT25,
    'Five reasons Sri Lanka should go for another IMF': 'Opinion column.',
    'Beneficial Ownership registration': 'Opinion column on compliance burden.',
    'Budget blues': 'Budget editorial.',
    'Cheap loans, digital promises': 'Budget commentary.',
    'ADB urges': 'ADB forum remarks on trade reform.',
    'District Development Projects': 'Development spending remarks; not financial.',
    'loses Rs549bn to alcohol, tobacco': 'Health-cost study; not financial.',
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
ACCEPT = {}  # no publisher coverage issues today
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
