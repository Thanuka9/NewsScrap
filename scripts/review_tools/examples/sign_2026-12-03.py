"""Signed decisions for Thursday 3 December 2026 (covers 2 Dec after its 10:49 send, and 3 Dec).

Inclusive; Budget kept to the financial domain; repeats of the 1 and 2 Dec editions and
duplicates out; other papers' reports linked.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
REVIEWER = 'Claude (reviewing for thanuka)'
D = Path('data/processed/reports/2026-12-03/window_1d')
rev = Path(json.loads((D / 'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
queue = list(csv.DictReader((rev / 'review_queue.csv').open(encoding='utf-8-sig')))
trace = list(csv.DictReader((rev / 'article_decision_trace.csv').open(encoding='utf-8-sig')))
K, O, M, X, B = 'KEY_BANKING_SUPERVISORY', 'OTHER_FINANCIAL_SECTOR', 'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT', 'BANKING_SECTOR_DEVELOPMENTS'
SENT1, SENT2 = 'sent on 1 Dec.', 'sent on 2 Dec.'
IMF = 'US$340 million unlocked'
TBILL = 'T-Bill auction averages unchanged'
CSE = 'CSE edges up on dull trading'
SANASA = 'Sanasa Life plans equity raise'
LOLCSEC = 'LOLC Securities partners StartX'
JANA = 'Continental Insurance'
SIYA = 'Siyapatha Finance signs MoU with Ideal Motors'

INCLUDE = {
    # CBSL & Bank Supervisory (bank leadership and ownership)
    'Senerath to retire from Cargills Bank': (K, 'Cargills Bank MD/CEO succession.', None),
    'LOLC Holdings sells 14.97% stake in HDFC Bank': (K, 'LOLC sells its 14.97% stake in HDFC Bank (bank ownership).', None),
    # Banking sector developments
    'DFCC Bank puts LKR 2 Mn for grabs': (B, 'DFCC year-end remittance campaign.', None),
    'Seylan Bank enters strategic alliance with CR & FC': (B, 'Seylan Bank rugby club banking partnership.', None),
    # Other financial
    'CBC Finance to list 14.50-pct debentures': (O, 'CSE approval to list; 14.5% five-year coupon (new figures after the 30 Nov plan and 1 Dec rating).', None),
    SANASA: (O, 'Sanasa Life plans an equity raise to regain an investment-grade rating.', None),
    'Sanasa Life Insurance debt securities remain on CSE watch list': (O, 'Same insurer: debt securities stay on the CSE watch list.', SANASA),
    JANA: (O, 'Janashakthi’s Rs 5.14 b purchase of Continental Insurance lapses.', None),
    LOLCSEC: (O, 'LOLC Securities young-investor programme.', None),
    'Autodirect-Vallibel Finance hold vehicle promo': (O, 'Finance company vehicle promotion.', None),
    'Siyapatha Finance extends Western Province network': (O, 'Finance company new branch.', None),
    SIYA: (O, 'Siyapatha Finance vehicle leasing partnership.', None),
    'Siyapatha Finance joins hands with Ideal Motors': (O, 'Same partnership.', SIYA),
    # Markets and external
    TBILL: (M, 'Only 10% of the Rs 60 b of T-bills sold; yields unchanged from before the rate hike.', None),
    'sells only 10.09-pct of offered Treasury bills': (M, 'Same auction.', TBILL),
    CSE: (M, 'Tuesday 2 Dec CSE close.', None),
    'CSE stabilizes as ASPI snaps four-session': (M, 'Same session (same index figures).', CSE),
    'Late selling triggers modest uptick in yields': (M, 'Bond market, 2 Dec.', None),
    'rupee closes at 332.90/333.00': (M, '2 Dec rupee close.', None),
    'CSE ends two-month losing streak in Nov.': (M, 'CSE November monthly performance.', None),
    'Foreign investors pull $ 175 m from CSE': (M, 'Foreign outflow from the CSE at $175 m in 10 months, the most since 2021.', None),
    'JF Packaging public float increases to 38%': (M, 'JF Packaging public float rises to 38% (new figure after the 27 Nov stake purchase).', None),
    # Macro
    IMF: (X, 'IMF Board completes the seventh EFF review; about $340 m released.', None),
    'IMF Board reviews Sri Lanka’s seventh EFF': (X, 'Same IMF Board decision.', IMF),
    'IMF Greenlights US$340 Mn': (X, 'Same IMF Board decision.', IMF),
    'Govt. signs $ 200 m ADB loan for climate-resilient water': (X, 'Government signs a $200 m ADB loan for climate-resilient water supply.', None),
}
EXCLUDE = {
    'Indices close on a mixed note': 'Monday 1 Dec session, ' + SENT2,
    'stocks close flat, banks lead low turnover': 'Same Tuesday session; its S&P SL20 figure (+0.12%, 6,010) differs from CSE data (-0.02%, 6,002); Daily FT used.',
    'Heavy profit-takings drive CSE indices': 'Same Tuesday session; its ASPI change (+17.5) differs from CSE data (+3.87); Daily FT used.',
    'Bond yields increase; activity moderate': 'Monday 1 Dec bond session, ' + SENT2,
    'Cabinet approves tabling of SCL regulations': 'Food levy changes ' + SENT2,
    'Tax hurdles, red tape and trade barriers': 'Remarks at the Sampath Bank Economic Forum, sent on 1 Dec.',
    'money laundering’ pre-trial conference': 'Court procedural step.',
    'RAMIS coded on wrong law': 'Tax expert commentary.',
    'THASL at 2026 AGM': 'Hotel association AGM.',
    'Anchoring the future of Sri Lanka’s financial markets': 'Profile interview.',
    'anti-profiteering laws': 'Budget commentary.',
    'Minister calls for stronger construction industry': 'Construction industry remarks; not financial.',
    'Appreciating Govt. investment amid construction': 'Budget commentary.',
    'Govt has stabilised economy within two years': 'Political remarks.',
    'Limited Fiscal Space Leaves Little Room': 'Think-tank remarks.',
    'Sajith alleges NPP taxing public': 'Political remarks.',
    'LOLC expands tea footprint': 'Plantation acquisitions; not financial.',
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
        'UNRESOLVED_FETCH_OR_DISCOVERY': 'Website behind a Cloudflare check; collected from the site-wide RSS feed, read to the window start (the 08:00 attempt timed out; the 08:19 rerun read it).',
        'INVALID_ARTICLE_EXTRACTION': ('Short feed items checked by hand: cartoons, an obituary, an envoy posting, foreign wires (Estonia, Papua), '
                                       'a court bail, a tuition ban, a magazine launch, a business award, and data notes (coconut prices, '
                                       'exchange rates, CSE statistics) covered by other reports; none a missed financial story.'),
        'COLLECTOR_HEALTH:PARTIAL_ERROR': 'Partial only because of those short items.',
    },
    'Ceylon Today': {
        'COLLECTOR_HEALTH:PARTIAL_ERROR': ('Finance section listing pages failed to page; the WordPress feed was read completely, '
                                           'so no article was missed.'),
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
