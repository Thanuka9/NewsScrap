"""Bilingual Sinhala decisions for 10 December 2026 (Claude reviewing for thanuka).

Same rules as bilingual_sinhala_2026-12-09.py: a Sinhala story stays in even when the English
edition carries the same story (different readers, editor 9 Dec 2026); only repeats inside the
Sinhala section are held, including stories the Sinhala packets of 8-9 Dec already carried.
Summaries are whole lead sentences copied from the collected body, 80 to 130 words; WRITTEN
covers stories that copying cannot reach. Run from the repository root.
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, '.')
from pilots.sinhala_news.bilingual import approved_stories  # noqa: E402

REVIEWER = 'Claude (reviewing for thanuka)'
RUNS = Path('pilots/sinhala_news/runs')
# id: (decision, event_group, reason)
DECISIONS = {
    'bilingual-review-20261210-103200-5081df5e': {
        'sinhala.adaderana.lk/255959': ('include', 'supplementary-23b', 'CoPF approves the Rs 23.4 b supplementary estimate (NSB, HDFC Bank) and Rs 4 b for fertiliser (also English 10 Dec).'),
        'www.lankadeepa.lk/701867': ('hold', '', 'Same supplementary-estimate report as sinhala.adaderana.lk/255959 in this packet.'),
        'biz.adaderana.lk/250462': ('include', 'adb-agri-loan', 'ADB $100 m agricultural value-chain finance loan (also English 10 Dec).'),
        'www.lankadeepa.lk/701836': ('include', 'revenue-oct', 'Government revenue Rs 5,027.4 b in Jan-Oct, up 16% (English carried tax revenue on 7 Dec).'),
        'www.lankadeepa.lk/701838': ('hold', '', 'Budget deficit Rs 78.6 b: the Sinhala section carried it on 9 Dec (biz.adaderana.lk/250446).'),
        'www.lankadeepa.lk/701837': ('hold', '', 'Seylan Bank stake: the Sinhala section carried it on 9 Dec (biz.adaderana.lk/250447).'),
        'biz.adaderana.lk/250457': ('hold', '', 'HNB General Fitch upgrade: the Sinhala section carried it on 9 Dec.'),
        'www.lankadeepa.lk/701822': ('hold', '', 'Janashakthi Finance HR award: the Sinhala section carried it on 8 Dec (biz.adaderana.lk/250433).'),
        'www.lankadeepa.lk/701839': ('include', 'senfin-money-supply', 'SenFin Research: money supply up 11.1% to Rs 17.19 tr, private credit behind inflation.'),
        'biz.adaderana.lk/250465': ('include', 'mastercard-growth-2027', 'Mastercard Economics Institute: 2027 growth 3.8%, inflation 6.3%.'),
        'www.lankadeepa.lk/701864': ('include', 'microfinance-survey', 'Samurdhi microfinance borrower survey to a parliamentary subcommittee (also English 10 Dec).'),
        'www.lankadeepa.lk/701829': ('include', 'insureme-h1', 'InsureMe H1 revenue up 38%, profit up 108% (English sent the results on 1 Dec).'),
        'www.lankadeepa.lk/701834': ('include', 'alfa-fire-maxaire', 'Alfa Fire Services PLC buys 99.55% of Maxaire for Rs 129.4 m.'),
        'www.lankadeepa.lk/701827': ('include', 'peoples-euromoney', "People's Bank named Best Digital Bank in Sri Lanka (Euromoney 2026)."),
        'biz.adaderana.lk/250464': ('include', 'combank-business-today', 'Commercial Bank first in Business Today Top Corporates 2026.'),
        'biz.adaderana.lk/250475': ('include', 'hnb-cards-christmas', 'HNB card Christmas discounts up to 70% (English carried it on 8 Dec).'),
        'www.lankadeepa.lk/701824': ('include', 'hnb-sos', 'HNB invests Rs 3.2 m in SOS vocational training.'),
        'www.lankadeepa.lk/701825': ('include', 'combank-art', 'Commercial Bank children’s art competition winners.'),
        'biz.adaderana.lk/250471': ('include', 'ceylinco-classroom', 'Ceylinco Life donates its 90th classroom (English carried it on 4 Dec).'),
        'sinhala.adaderana.lk/255954': ('include', 'crop-insurance-floods', 'Agricultural and Agrarian Insurance Board to pay for flood-damaged crops.'),
        'sinhala.adaderana.lk/255927': ('include', 'tourist-arrivals-dec', 'Tourist arrivals 2,132,313 for the year to 6 Dec (also English 10 Dec).'),
        'sinhala.adaderana.lk/255952': ('hold', '', 'Same tourist-arrivals data as sinhala.adaderana.lk/255927 in this packet.'),
        'biz.adaderana.lk/250461': ('hold', '', 'Same tourist-arrivals data as sinhala.adaderana.lk/255927 in this packet.'),
    },
}
OUT_REASON = 'Outside the financial domain.'
NOTES = {
    'sinhala.adaderana.lk/255949': 'US Federal Reserve decision; no Sri Lankan link (English left it out on 10 Dec).',
    'sinhala.adaderana.lk/255951': 'Foreign company pay; no Sri Lankan link.',
    'www.lankadeepa.lk/701794': 'US grant for digital transformation; aid for digital infrastructure stays out.',
    'biz.adaderana.lk/250463': 'US grant for digital transformation; aid for digital infrastructure stays out.',
    'sinhala.adaderana.lk/255937': 'US grant for digital transformation; aid for digital infrastructure stays out.',
    'biz.adaderana.lk/250474': 'Government digital-ID contract (Infosys); not the financial domain.',
    'sinhala.adaderana.lk/255936': 'Government digital-ID contract (Infosys); not the financial domain.',
    'www.lankadeepa.lk/701861': 'Government digital-ID contract (Infosys); not the financial domain.',
    'biz.adaderana.lk/250473': 'Government cyber-security centre; no financial link (editor, 9 Dec 2026).',
    'www.lankadeepa.lk/701828': 'Long commentary on crisis recovery; opinion stays out.',
    'biz.adaderana.lk/250466': 'Tea trade (English left it out on 10 Dec).',
    'sinhala.adaderana.lk/255900': 'Food prices.',
    'sinhala.adaderana.lk/255904': 'Court case on misuse of state funds by a former minister; politics, not the financial sector.',
}

# Where the body opens with deck lines or a photo caption, the excerpt starts at the lead sentence.
START = {
    'www.lankadeepa.lk/701836': '2026 වසරේ ජනවාරි සිට',
    'www.lankadeepa.lk/701839': 'මෙවර රට තුළ ඉහළ යමින්',
    'www.lankadeepa.lk/701829': 'ශ්‍රී ලංකාවේ කොටස් වෙළෙඳපොළේ ලැයිස්තුගත පළමු',
    'www.lankadeepa.lk/701824': 'හැටන් නැෂනල් බැංකුව ශ්‍රී ලංකාවේ SOS',
    'www.lankadeepa.lk/701825': 'අධ්‍යාපනය නගාසිටුවමින්',
    'biz.adaderana.lk/250464': '‘බිස්න්ස් ටුඩේ’ සගරාව',
}

# Summaries written from the article where copying cannot reach 80 words. 250462: the third
# sentence alone is about 80 words, so the lead runs past 130; this keeps the article's own
# sentences on the loan, its parts, the 2026-2031 term and the 13 lenders, plus the signing date.
WRITTEN = {
    'biz.adaderana.lk/250462': ' '.join([
        'ශ්‍රී ලංකා රජය, කෘෂිකාර්මික අගය දාම මූල්‍යකරණ හා වාණිජකරණ අංශ සංවර්ධන වැඩසටහන ක්‍රියාත්මක කිරීම සඳහා ඇමරිකානු එක්සත් ජනපද ඩොලර් මිලියන 100ක ණය පහසුකමක් ලබාගැනීමේ අරමුණින් ආසියානු සංවර්ධන බැංකුව (ADB) සමඟ සාකච්ඡා පවත්වන ලදී.',
        'මෙම වැඩසටහන, ඇමරිකානු එක්සත් ජනපද ඩොලර් මිලියන 30ක ප්‍රතිපත්ති පාදක ණය (අයවැය සහාය මූල්‍යකරණය) සංරචකයකින් සහ ඇමරිකානු එක්සත් ජනපද ඩොලර් මිලියන 70ක මූල්‍ය මැදිහත්වීම් ණය (Financial Intermediation Loan) සංරචකයකින් සමන්විත වන අතර, ඊට ඇමරිකානු එක්සත් ජනපද ඩොලර් මිලියන 2.5ක ප්‍රදානයක්ද ඇතුළත් වේ.',
        'මෙම වැඩසටහන 2026 සිට 2031 දක්වා කාලය තුළ ක්‍රියාත්මක කිරීමට නියමිතය.',
        'මූල්‍ය මැදිහත්වීම් ණය සංරචකය යටතේ සහභාගී මූල්‍ය ආයතන 13ක් හරහා තෝරාගත් කෘෂිකාර්මික අගය දාමයන්ට සම්බන්ධ සුදුසුකම් ලත් සුළු පරිමාණ ගොවීන් සහ සුළු හා මධ්‍ය පරිමාණ ව්‍යවසායයන් (SMEs) සඳහා මූල්‍ය පහසුකම් සපයනු ලැබේ.',
        'ණය ගිවිසුම් 2026 දෙසැම්බර් 08 වන දින අත්සන් තබන ලදී.',
    ]),
    # 250465: the copied lead runs into a subheading glued to the next word ("අභියෝගMastercard").
    'biz.adaderana.lk/250465': ' '.join([
        'මැදපෙරදිග කලාපීය නොසන්සුන්තාවයන් සහ දේශීය උද්ධමන පීඩනයන් පවතින පසුබිමක වුවද, 2027 වසරේදී ශ්‍රී ලංකාව සියයට 3.8ක මූර්ත දළ දේශීය නිෂ්පාදිතයේ (GDP) වර්ධන වේගයක් රඳවා ගැනීමට හැකිවනු ඇතැයි Mastercard Economics Institute (MEI) පුරෝකථනය කරයි.',
        "කෙසේ වෙතත්, එම වසර තුළ ශ්‍රී ලංකාවේ උද්ධමනය සියයට 6.3 ක ඉහළ මට්ටමක පවතිනු ඇතැයි ද එම ආයතනය නිකුත් කළ නවතම 'Economic Outlook 2027' වාර්තාවෙහි සඳහන් වේ.",
        'Mastercard Economics Institute විශ්ලේෂණයට අනුව, ශ්‍රී ලංකාවේ ආර්ථික සංවර්ධනය මැදපෙරදිග සිදුවන වර්ධනයන් කෙරෙහි දැඩි ලෙස සංවේදී වේ.',
        'දකුණු ආසියාතික කලාපයේ අනෙකුත් රටවල් හා සැසඳීමේදී, ශ්‍රී ලංකාව සඳහා පුරෝකථනය කර ඇති 3.8% ක වර්ධන වේගය බංග්ලාදේශයට වඩා ඉහළ මට්ටමක පවතී.',
        'කෙසේ වෙතත්, 7.2% ක ඉහළ ආර්ථික වර්ධනයක් සහ 4.7% ක උද්ධමනයක් අපේක්ෂා කරන ඉන්දියාවට වඩා ශ්‍රී ලංකාව පසුපසින් සිටී.',
    ]),
    # 701827: the copied lead ends on "said as follows" before a quote; the bank's figures replace it.
    'www.lankadeepa.lk/701827': ' '.join([
        'මහජන බැංකුව, ‘Euromoney Awards for Excellence 2026’ උළෙලේදී ‘ශ්‍රී ලංකාවේ හොඳම ඩිජිටල් බැංකුව’ ලෙස සම්මානයට පාත්‍ර වේ.',
        'මේ තුළින් මෙරට මූල්‍ය ක්ෂේත්‍රයේ ප්‍රමුඛයකු ලෙස ඩිජිටල් පරිවර්තනය, තාක්ෂණික නවෝත්පාදනය සහ ගනුදෙනුකාර කේන්ද්‍රීය බැංකුකරණය සඳහා වන මහජන බැංකුවේ කැපවීම වඩාත් තහවුරු වෙයි.',
        'ශ්‍රී ලංකාවේ ප්‍රමුඛතම බැංකුවක් වන මහජන බැංකුව, රුපියල් ට්‍රිලියන 3.9 කට අධික වත්කම්වලට හිමිකම් කියන අතර, දිවයින පුරා විශාලතම ශාඛා සහ සේවා මධ්‍යස්ථාන 746ක ජාලය හා ස්වයං බැංකුකරණ ඒකක 300 කට අධික ප්‍රමාණයක් සමගින් මිලියන 15.2කට අධික ගනුදෙනුකරුවන් පිරිසකට සේවය සපයයි.',
        'මෙරට ඩිජිටල් බැංකුකරණයේ ප්‍රමුඛයා වන මහජන බැංකුවේ ඩිජිටල් ගනුදෙනුකරුවන් මිලියන 4කට අධිකය.',
        'එමෙන්ම මහජන බැංකුව සිය තොරතුරු ආරක්ෂණ කළමනාකරණ පද්ධතිය (ISMS) සඳහා ISO/IEC 27001:2022 සහතිකය හිමි කරගෙන ඇති අතර, එය ලබාගත් මෙරට ප්‍රථම රාජ්‍ය බැංකුව මහජන බැංකුවයි.',
    ]),
}
# Copied leads whose first word is glued to a photo caption, so the copy cannot start on a word
# boundary; the text is the article's own, signed by the reviewer.
DETACHED = {'biz.adaderana.lk/250464'}

ABBREVIATIONS = {'රු.', 'රැ.', 'බි.', 'මි.', 'ඩො.', 'අ.', 'ශ්‍රී.'}


def sentence_end(word, following=''):
    """A full stop ends the sentence unless it closes an abbreviation such as රු. බි. or පී.එල්.සී."""
    return word.endswith(('.', '?', '!')) and '.' not in word[:-1] and word not in ABBREVIATIONS


def sentences(text):
    current = []
    for word in text.split():
        current.append(word)
        if len(current) >= 6 and sentence_end(word):
            yield current
            current = []
    if current:
        yield current


def excerpt(key, body, least=80, most=130):
    """Whole lead sentences of the body (after any byline), 80 to 130 words, or None."""
    text = ' '.join(body.split())
    if key in START:
        text = text[text.index(START[key]):]
    elif text.startswith('('):
        text = text[text.index(')') + 1:].strip()
    if len(body.split()) < least:
        return ' '.join(body.split())
    taken = []
    for sentence in sentences(text):
        taken.extend(sentence)
        if len(taken) >= least:
            break
    return ' '.join(taken) if least <= len(taken) <= most else None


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
                text, by = (WRITTEN[row['id']], REVIEWER) if row['id'] in WRITTEN else (excerpt(row['id'], bodies[row['id']]), '')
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
