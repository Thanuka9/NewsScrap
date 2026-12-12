import re, html, shutil
from pathlib import Path
D=Path('data/processed/reports/2026-12-03/window_1d')
f=D/'Daily Financial Sector News Brief 2026-12-03.html'
bak=D/'Daily Financial Sector News Brief 2026-12-03.html.before_summary_edit.bak'
if not bak.exists():
    shutil.copy2(f, bak)
p=bak.read_text(encoding='utf-8')
NEW={
 'Seylan Bank enters strategic alliance':
  'Seylan Bank PLC has become the Official Banking Partner of the Ceylonese Rugby & Football Club (CR & FC), one of Sri Lanka’s oldest sporting clubs, founded in 1922.',
 'Sanasa Life plans equity raise':
  'Sanasa Life Insurance Company PLC plans to raise equity capital to lift its credit rating back to investment grade within 18 months, resolving the issues that keep its debt securities on the CSE Watch List, the company said. The securities were moved to the Watch List from 9 January 2026 after its rating was downgraded below investment grade.',
 'Siyapatha Finance extends Western Province network':
  'Siyapatha Finance PLC opened its 70th branch in Kottawa, Colombo District, where High-Level Road meets the Southern Expressway, expanding its presence in the Western Province.',
 'Autodirect-Vallibel Finance hold vehicle promo':
  'Autodirect and Vallibel Finance PLC held a three-day vehicle promotion in Colombo, with finance and lease facilities approved within three hours for eligible buyers, alongside discounts on selected models.',
 'T-Bill auction averages unchanged':
  'At the weekly Treasury bill auction on 2 December, weighted average yields were unchanged from the last successful auction on 18 November, before the Central Bank’s 25 basis point rate rise: 9.35%, 9.43% and 9.95% on the 91-, 182- and 364-day bills. Only 10.09% of the Rs. 60 billion offered was accepted, a 19-month low, following the rejection of all bids at the previous week’s auction.',
 'Govt. signs $ 200 m ADB loan':
  'The Government signed a $200 million loan agreement with the Asian Development Bank on 1 December for the Climate Resilient Sustainable Water Supply and Sanitation Project, covering Colombo, the Southern Province and Jaffna. The project costs $261.3 million in total, with the Government providing $61.3 million, and will improve water supply for about 1.34 million people in the Western and Southern provinces and sanitation for about 248,000 people in the Northern Province.',
}
done=set()
def fix(m):
    s=m.group(0)
    t=html.unescape(re.sub('<.*?>','',re.search(r'<h3>(.*?)</h3>',s,re.S).group(1))).strip()
    for k,v in NEW.items():
        if t.startswith(k):
            done.add(k)
            return re.sub(r'(<p class="context-summary">).*?(</p>)', lambda x: x.group(1)+html.escape(v,quote=False)+x.group(2), s, count=1, flags=re.S)
    return s
p=re.sub(r'<article class="(?:priority|context)-card".*?</article>',fix,p,flags=re.S)
assert done==set(NEW), set(NEW)-done
f.write_text(p,encoding='utf-8')
print('summaries fixed',len(done))
