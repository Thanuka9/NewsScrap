"""Bilingual Sinhala decisions for 11 December 2026 (Claude reviewing for thanuka).

Same rules as bilingual_sinhala_2026-12-09.py: a Sinhala story stays in even when the English
edition carries the same story (different readers, editor 9 Dec 2026); only repeats inside the
Sinhala section are held, including stories the Sinhala packets of 9-10 Dec already carried.
Summaries are whole lead sentences copied from the collected body, 80 to 130 words; WRITTEN
covers stories that copying cannot reach. Run from the repository root.
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, '.')
from pilots.sinhala_news.bilingual import approved_stories, lead_excerpt  # noqa: E402

REVIEWER = 'Claude (reviewing for thanuka)'
RUNS = Path('pilots/sinhala_news/runs')
# id: (decision, event_group, reason)
DECISIONS = {
    'bilingual-review-20261211-103217-d1cbf463': {
        'biz.adaderana.lk/250484': ('include', 'amana-takaful-stake', 'Janashakthi PLC buys 25.88% of Amana Takaful for Rs 2.2 b, taking it to 28% (also English 11 Dec).'),
        'biz.adaderana.lk/250478': ('include', 'rdb-lankaputhra', 'COPE: RDB made Rs 784 m extra provisions for Lankaputhra Development Bank bad loans (also English 11 Dec).'),
        'sinhala.adaderana.lk/255978': ('include', 'ev-tax-policy', 'Finance Ministry drafting a vehicle and EV tax policy after the IMF asked for the surcharge to go (also English 11 Dec).'),
        'biz.adaderana.lk/250483': ('hold', '', 'Same committee session as sinhala.adaderana.lk/255978 in this packet.'),
        'biz.adaderana.lk/250477': ('include', 'visa-festive-payments', 'Visa advice on spotting fake offers and protecting card details (payments and fraud).'),
        'www.lankadeepa.lk/701895': ('include', 'peoples-jpura-workshop', "People's Bank banking workshop for J'pura university students."),
        'www.lankadeepa.lk/701894': ('hold', '', 'HNB General Fitch upgrade: the Sinhala section carried it on 9 Dec.'),
        'www.lankadeepa.lk/701897': ('hold', '', 'Commercial Bank Business Today ranking: the Sinhala section carried it on 10 Dec (biz.adaderana.lk/250464).'),
        'sinhala.adaderana.lk/255959': ('hold', '', 'Supplementary estimates: the Sinhala section carried this report on 10 Dec.'),
        'www.lankadeepa.lk/701867': ('hold', '', 'Supplementary estimates: the Sinhala section carried them on 10 Dec.'),
        'sinhala.adaderana.lk/255952': ('hold', '', 'Tourist arrivals: the Sinhala section carried them on 10 Dec.'),
        'www.lankadeepa.lk/701864': ('hold', '', 'Microfinance survey: the Sinhala section carried this report on 10 Dec.'),
        'sinhala.adaderana.lk/255954': ('hold', '', 'Crop compensation: the Sinhala section carried this report on 10 Dec.'),
        'www.lankadeepa.lk/701896': ('hold', '', 'HNB card discounts: the Sinhala section carried them on 10 Dec (biz.adaderana.lk/250475).'),
        'biz.adaderana.lk/250475': ('hold', '', 'HNB card discounts: the Sinhala section carried this report on 10 Dec.'),
    },
}
OUT_REASON = 'Outside the financial domain.'
NOTES = {
    'sinhala.adaderana.lk/255949': 'US Federal Reserve decision; no Sri Lankan link (English left it out on 10 Dec).',
    'sinhala.adaderana.lk/255951': 'Foreign company pay; no Sri Lankan link.',
    'sinhala.adaderana.lk/256008': 'India-UAE trade target; no Sri Lankan link.',
    'www.lankadeepa.lk/701883': 'Government cyber-security centre; no financial link (editor, 9 Dec 2026).',
    'www.lankadeepa.lk/701898': 'Long commentary on human capital; opinion stays out.',
    'sinhala.adaderana.lk/255972': 'Arrest over a former political fund; politics, not the financial sector.',
    'sinhala.adaderana.lk/255984': 'Arrest over a former political fund; politics, not the financial sector.',
    'sinhala.adaderana.lk/256009': 'Expressway issues at CoPF; not the financial domain.',
}

# Where the body opens with a general lead, the excerpt starts at the lead sentence on the story.
START = {
    'biz.adaderana.lk/250477': 'උත්සව සමයේ ආකර්ෂණීය දීමනා අතර ව්‍යාජ',
}

# Summaries written from the article. 250478: the copied lead's second sentence is meeting
# procedure; the article's own sentences on the bad-loan figures replace it.
WRITTEN = {
    'biz.adaderana.lk/250478': ' '.join([
        'ලංකාපුත්‍ර සංවර්ධන බැංකුව ප්‍රාදේශීය සංවර්ධන බැංකුව (RDB) සමඟ ඒකාබද්ධ කිරීමේදී එහි පැවති ඉහළ අක්‍රිය ණය ප්‍රමාණය හේතුවෙන් ප්‍රාදේශීය සංවර්ධන බැංකුවට රුපියල් මිලියන 784ක අමතර මූල්‍ය වෙන්කිරීමක් (Additional Provisioning) සිදු කිරීමට සිදුව ඇති බව පොදු ව්‍යාපාර පිළිබඳ කාරක සභාවේදී (COPE) අනාවරණය විය.',
        'ලංකාපුත්‍ර සංවර්ධන බැංකුව ප්‍රාදේශීය සංවර්ධන බැංකුව වෙත පවරා ගන්නා අවස්ථාවේදී එහි මුළු ණය ප්‍රමාණයෙන් 39% පමණ අක්‍රිය ණය (Non-Performing Loans) බවට පත්ව තිබූ බව මෙහිදී අනාවරණය වූයේය.',
        'එම අක්‍රිය ණය ප්‍රමාණය රුපියල් බිලියන 2.5කට ආසන්න වූ අතර, පවරා ගැනීමෙන් පසු වසර හතක කාලයක් තුළ රුපියල් බිලියන 1.4කට ආසන්න මුදලක් අයකර ගැනීමට ප්‍රාදේශීය සංවර්ධන බැංකුවට හැකි වී තිබේ.',
        'ඒ අනුව, තවදුරටත් අයකර ගැනීමට ඇති අක්‍රිය ණය ශේෂය රුපියල් බිලියන 1.1කට ආසන්න බව ද සාකච්ඡාවේදී සඳහන් විය.',
    ]),
}
DETACHED = set()

for packet_id, chosen in DECISIONS.items():
    review = RUNS / packet_id
    packet = json.loads((review / 'packet.json').read_text(encoding='utf-8'))
    bodies = {row['id']: row['body'] for row in packet['articles']}
    path = review / 'decisions.csv'
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        fields = list(reader.fieldnames)
        rows = list(reader)
    assert set(chosen) <= {row['id'] for row in rows}, set(chosen) - {row['id'] for row in rows}
    if 'summary_by' not in fields:
        fields.insert(fields.index('reason') + 1, 'summary_by')
    for row in rows:
        if row['id'] in chosen:
            decision, group, reason = chosen[row['id']]
            text, by = '', ''
            if decision == 'include':
                text, by = (WRITTEN[row['id']], REVIEWER) if row['id'] in WRITTEN else (lead_excerpt(bodies[row['id']], START.get(row['id'])), '')
                by = REVIEWER if row['id'] in DETACHED else by
                if not text:
                    raise SystemExit(f"{row['id']}: copying cannot reach 80 words; write its summary in WRITTEN")
            row.update(decision=decision, event_group=group, english_id='', excerpt=text, summary_by=by,
                       reason=f'{reason} Signed: {REVIEWER}.')
        else:
            row.update(decision='', event_group='', english_id='', excerpt='', summary_by='',
                       reason=NOTES.get(row['id'], OUT_REASON))
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    included, reviewed = approved_stories(packet, path)
    print(packet_id, len(rows), 'rows:', len(included), 'include,', len(reviewed) - len(included), 'hold')
