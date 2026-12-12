"""Editor-requested addition for 3 Dec 2026: Steve Hanke's criticism of the Central Bank.

The story ran only on Ada Derana (2 Dec, 20:49, after the 2 Dec send), which was not yet a
collected source; the operator asked for it in today's edition without re-running collection.
Added to the final brief as one Macro card; the sent file registered afterwards records it, so
later editions treat it as sent. Ada Derana is collected from 4 Dec 2026.
"""
from pathlib import Path
import shutil

D = Path('data/processed/reports/2026-12-03/window_1d')
final = D / 'Daily Financial Sector News Brief 2026-12-03.html'
backup = D / 'Daily Financial Sector News Brief 2026-12-03.html.before_editor_addition.bak'
if not backup.exists():
    shutil.copy2(final, backup)
page = backup.read_text(encoding='utf-8')
assert 'Steve Hanke' not in page

CARD = '''<article class="context-card" data-source-date="2026-12-02">
<div class="context-card-head"><div>
<div class="story-topline">Ada Derana <span class="dot">•</span> 2026-12-02</div>
<h3>Economist Steve Hanke criticises Central Bank as inflation overshoots target</h3>
</div></div><div class="compact-meta"><span class="topic-chip">Macroeconomic context</span></div>
<div class="summary-block"><div class="block-label">What happened</div><p class="context-summary">American economist Steve Hanke, Professor of Applied Economics at Johns Hopkins University, criticised the Central Bank of Sri Lanka over inflation, which at 8.5% in October was well above the 5% year-on-year target. In a post on X with a chart of Sri Lanka’s inflation rate, he referred to the Central Bank as “the gang who can’t shoot straight”.</p></div>
<div class="relevance-block"><div class="block-label">Why it matters</div><p>Public criticism of the Central Bank’s inflation record adds to scrutiny of monetary policy after the November rate and SRR increases.</p></div>
<div class="context-bottom"><div class="source-list"><strong>Sources: </strong>
<a target="_blank" rel="noopener noreferrer" href="https://www.adaderana.lk/news/252629">Ada Derana</a>
</div></div>
</article>
'''

anchor = page.index('<h2>Macro &amp; Systemic Context</h2>')
end = page.find('</section>', anchor)
assert end > anchor, 'Macro section end not found'
last_card_end = page.rfind('</article>', anchor, end) + len('</article>')
page = page[:last_card_end] + '\n' + CARD + page[last_card_end:]
final.write_text(page, encoding='utf-8')
print('Hanke card added to', final.name)
