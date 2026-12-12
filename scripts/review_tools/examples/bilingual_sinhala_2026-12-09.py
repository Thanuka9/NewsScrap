"""Bilingual Sinhala decisions for 8 and 9 December 2026 (Claude reviewing for thanuka).

Fills decisions.csv of each day's bilingual review packet. Editor rule (9 Dec 2026): a Sinhala
story stays in even when the English edition carries the same story, because the two serve
different readers. Only repeats inside the Sinhala section are held (one report per event).
The English match is noted in the reason. Rows left blank are outside the financial domain.
Summaries are whole lead sentences copied from the collected Sinhala body, at least 80 words
like the English summaries (editor, 9 Dec 2026); WRITTEN covers stories that copying cannot reach.
Run from the repository root.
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
    'bilingual-review-20261208-124316-b9b84969': {
        'biz.adaderana.lk/250436': ('include', 'reserves-nov', 'Official reserves $7.25 b in November (also English 8 Dec, 1:16).'),
        'sinhala.adaderana.lk/255808': ('hold', '', 'Same reserves report as biz.adaderana.lk/250436 in this packet.'),
        'biz.adaderana.lk/250429': ('include', 'cbsl-fx-purchases', 'CBSL dollar purchases and sales over 11 months (also English 7 Dec).'),
        'www.lankadeepa.lk/701693': ('hold', '', 'Same CBSL dollar-purchase report as biz.adaderana.lk/250429 in this packet.'),
        'www.lankadeepa.lk/701711': ('include', 'smib-95', 'State Mortgage and Investment Bank 95th anniversary stamp.'),
        'biz.adaderana.lk/250438': ('include', 'hnb-united-motors', 'HNB and United Motors leasing partnership.'),
        'www.lankadeepa.lk/701694': ('include', 'bank-credit-govt-oct', 'Commercial-bank credit to government up Rs 29.1 b in October (CBSL data).'),
        'www.lankadeepa.lk/701690': ('include', 'bank-credit-private-oct', 'Commercial-bank credit to the private sector up Rs 128 b in October (CBSL data).'),
        'www.lankadeepa.lk/701692': ('include', 'hnb-lending-2027', 'HNB MD: banks will tighten lending criteria in 2027.'),
        'www.lankadeepa.lk/701687': ('include', 'asiri-stake', 'Asiri group sells 17.98% of Asiri Surgical Hospital (listed share deal).'),
        'www.lankadeepa.lk/701686': ('include', 'lankem-rights', 'Lankem Developments Rs 2.9 b rights issue.'),
        'www.lankadeepa.lk/701685': ('include', 'lankem-kotagala', 'Lankem to buy 51.43% of Kotagala Plantations for Rs 2.83 b.'),
        'www.lankadeepa.lk/701682': ('include', 'vallibel-finance', 'Vallibel Finance revenue up 54.8% (finance company results).'),
        'biz.adaderana.lk/250433': ('include', 'janashakthi-finance-award', 'Janashakthi Finance HR award (finance company).'),
        'www.lankadeepa.lk/701669': ('include', 'matara-coop-fraud', 'Matara co-op deposit fraud: vehicles bought with the money.'),
        'www.lankadeepa.lk/701643': ('include', 'inflation-outlook', 'Finance Ministry Budget report: inflation back to 5% in the second half of 2027.'),
        'www.lankadeepa.lk/701696': ('include', 'cse-women-forum', 'CSE capital-market forum for women-led businesses (also in an earlier English edition).'),
    },
    'bilingual-review-20261209-103152-0265450b': {
        'biz.adaderana.lk/250457': ('include', 'hnb-general-fitch', 'Fitch upgrades HNB General Insurance to A+(lka) (English carried it on 20 Nov).'),
        'sinhala.adaderana.lk/255884': ('include', 'export-target', 'Export revenue target $36 b by 2030 (also English 9 Dec, 1:18).'),
        'sinhala.adaderana.lk/255882': ('include', 'wele-suda-ml', 'Wele Suda money-laundering case put off to 28 January (also English 9 Dec, 1:4).'),
        'biz.adaderana.lk/250455': ('include', 'cse-close', 'CSE below 21,000 on Rs 5.5 b turnover (also English 9 Dec, 1:17).'),
        'www.lankadeepa.lk/701770': ('include', 'imf-growth-2027', 'IMF 2027 growth forecast 3.9% (also English 9 Dec, 1:21).'),
        'www.lankadeepa.lk/701767': ('include', 'insurers-gwp', 'Listed insurers gross written premium up 20%.'),
        'biz.adaderana.lk/250447': ('include', 'seylan-stake', 'Lanwa buys 9.99% of Seylan Bank (also English 9 Dec, 1:2).'),
        'sinhala.adaderana.lk/255861': ('include', 'ditwah-supplementary', 'Rs 260 b Ditwah supplementary estimate (also English 9 Dec, 1:20).'),
        'www.lankadeepa.lk/701745': ('hold', '', 'Same Ditwah supplementary report as sinhala.adaderana.lk/255861 in this packet.'),
        'biz.adaderana.lk/250446': ('include', 'budget-deficit-oct', '10-month Budget deficit Rs 78.6 b (English carried it on 8 Dec).'),
        'www.lankadeepa.lk/701740': ('include', 'unemployment-q2', 'Unemployment 4.0% in Q2 2026 (Finance Ministry report).'),
    },
}
OUT_REASON = 'Outside the financial domain.'
NOTES = {
    'sinhala.adaderana.lk/255859': 'Government cyber-security projects; no financial link (editor, 9 Dec 2026).',
    'www.lankadeepa.lk/701698': 'Budget commentary; headline not in the financial domain.',
    'sinhala.adaderana.lk/255883': 'US grant for digital transformation; aid for digital infrastructure stays out.',
    'www.lankadeepa.lk/701794': 'US grant for digital transformation; aid for digital infrastructure stays out.',
}


# Where the body opens with run-on deck lines, the excerpt starts at the lead sentence.
START = {
    'www.lankadeepa.lk/701696': 'කාන්තාවන් විසින් මෙහෙයවනු',
    'www.lankadeepa.lk/701692': 'ඒ අනුව ඉදිරිපත් වන අභියෝග',
    'www.lankadeepa.lk/701682': '2026 සැප්තැම්බර් 30 දිනෙන්',
    'biz.adaderana.lk/250457': 'ෆිච් රේටිංස් (Fitch Ratings) ආයතනය',
    'www.lankadeepa.lk/701770': '2027 වසරේදී ආර්ථික වර්ධන',
    'www.lankadeepa.lk/701767': 'කොළඹ කොටස් වෙළෙඳපොළේ ලැයිස්තුගත රක්ෂණ',
}


# Summaries written from the article where copying cannot reach 80 words (none on 8-9 Dec).
WRITTEN = {}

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
    """Whole lead sentences of the body (after any byline), at least 80 words (editor, 9 Dec 2026).

    Returns None when whole sentences cannot land between 80 and 130 words: that story gets a
    summary written from the article (WRITTEN).
    """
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
