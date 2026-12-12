"""Print every headline and summary of a built brief, to read them for cut-offs and captions.

    python scripts/review_tools/summaries.py 2026-11-20

Each summary shows its word count. Editor, 9 Dec 2026: every summary has at least 80 words.
A summary marked SHORT needs one written from the article (fix_summaries script), unless the
article itself is shorter; the list at the end is the work to do.
"""
import html
import re
import sys
from pathlib import Path

MIN_WORDS = 80

day = sys.argv[1]
page = Path(f'data/processed/reports/{day}/window_1d/Daily Financial Sector News Brief {day}.html').read_text(encoding='utf-8')
short = []
for card in re.findall(r'<article class="(?:priority|context)-card".*?</article>', page, re.S):
    head = html.unescape(re.sub('<.*?>', '', re.search(r'<h3>(.*?)</h3>', card, re.S).group(1))).strip()
    body = re.search(r'<p class="context-summary">(.*?)</p>', card, re.S) or re.search(r'<p>(.*?)</p>', card, re.S)
    text = html.unescape(re.sub('<.*?>', '', body.group(1))).strip() if body else ''
    words = len(text.split())
    flag = '  SHORT' if words < MIN_WORDS else ''
    print(f'## {head}  [{words} words{flag}]')
    print('  ', text)
    print()
    if flag:
        short.append((words, head))
print(f'{len(short)} summaries under {MIN_WORDS} words: read each article and write one, unless the article is shorter.')
for words, head in short:
    print(f'  {words:3d}  {head}')
