import re, html, shutil
from pathlib import Path
D=Path('data/processed/reports/2026-11-27/window_1d')
f=D/'Daily Financial Sector News Brief 2026-11-27.html'
bak=D/'Daily Financial Sector News Brief 2026-11-27.html.before_summary_edit.bak'
if not bak.exists():
    shutil.copy2(f, bak)
p=bak.read_text(encoding='utf-8')
NEW={
 'Public consultation converges on 4-5% inflation target':
  'A public consultation on Sri Lanka’s inflation target drew about 100 responses that converged around 4-5%, with some calling for 7%, Central Bank of Sri Lanka (CBSL) officials told Parliament’s Committee on Public Finance (CoPF). They presented it as support for keeping the 5% target, saying the economy lacks the buffers to absorb shocks and that fiscal policy, not interest rates, is the main tool against supply shocks. The Monetary Policy Framework Agreement signed on 1 October 2026 retains the 5% target, the ±2 percentage point margin and headline CCPI inflation as the target variable.',
 'Janashakthi restates pre-IPO profit':
  'Janashakthi PLC cut its 2024/25 group profit by 10.5% to Rs. 4.69 billion after correcting prior-period errors, against the Rs. 5.24 billion shown in the prospectus for its Rs. 5 billion IPO in April, its audited accounts showed; profit attributable to shareholders fell 15.2% to Rs. 2.68 billion. The accounts showed its finance arm’s Tier I and total capital ratios below the regulatory minimums. Janashakthi Finance has since told the CSE it is compliant with the Central Bank’s capital adequacy requirements after a capital boost, with a Tier I ratio of 8.60% on 15 November against the 8.50% minimum.',
 'HNB returns as partner of Soul Sounds':
  'HNB PLC will sponsor Soul Sounds’ Moods of Christmas concert for a second year, with Cinnamon Grand Colombo, on 20 December at The Atrium, Cinnamon Grand. The concert forms part of the lifestyle events HNB offers its Private Banking clients.',
 'Commercial Bank of Ceylon presents Sri Lanka Sustainability Summit':
  'Commercial Bank of Ceylon PLC will present the Sri Lanka Sustainability Summit 2026, an initiative of the Sri Lanka Brand Forum, in Colombo on 7 December under the theme “Reimagining Sri Lanka’s Responsible Future”. The summit will look at how Sri Lankan companies can meet rising demands from climate risk, trade rules and global buyers; the organisers cite $1.23 billion of EU export earnings at risk if Sri Lanka loses GSP+ preferences.',
 'LOLC Finance expands branch network':
  'LOLC Finance PLC opened two new branches, in Pallepola and Katana, and moved its Horowpothana and Melsiripura branches to new premises, extending its islandwide network.',
 'APAC banks’ resilient fundamentals':
  'Fitch Ratings expects broadly sound banking conditions across Asia-Pacific in 2027, underpinning mainly ‘neutral’ sector outlooks: steady asset quality should cushion slower economic and loan growth in emerging markets, while higher interest rates support margins in developed markets. Japan, Hong Kong and the Philippines have ‘improving’ outlooks and Australia ‘deteriorating’. Downside risks include persistent inflation, tighter-for-longer monetary conditions, geopolitical tensions and weaker global growth.',
 'Sri Lanka rejects all bids at Treasury bill auction':
  'Sri Lanka’s Public Debt Management Office (PDMO) rejected all bids at the Rs. 80 billion Treasury bill auction held on Wednesday, 25 November, under the Central Bank’s direction on primary issuance. The rejection comes amid upward pressure on secondary market yields after the Central Bank raised its policy rate and the Statutory Reserve Ratio on 20 November. Before the hike, 3-, 6- and 12-month bills were quoted around 9.35%, 9.43% and 9.95%.',
 'Sri Lanka rupee closes at 332.80/333.10':
  'Sri Lanka’s rupee closed at 332.80/333.10 to the US dollar spot on Thursday, from 332.62/72 on Wednesday, while bond yields closed broadly steady, dealers said. A bond maturing on 01.08.2030 closed at 11.20/30 percent, down from 11.25/35 percent; one maturing on 15.10.2030 closed flat at 11.30/35 percent; and one maturing on 15.06.2034 closed at 12.05/10 percent, down from 12.10/20 percent.',
 'Top 36-pct PAYE tax threshold':
  'The income threshold for the top 36% PAYE tax bracket will be raised above Rs. 500,000 in the coming year or the year after, President Anura Kumara Dissanayake said, from Rs. 433,000 now and Rs. 308,000 when his government took office. Workers pay PAYE only above Rs. 162,500 a month. The planned change will cost Rs. 16 billion in revenue, after an estimated Rs. 60 billion loss from last year’s relief.',
 'VAT, SSCL reliefs cost Rs. 636 b':
  'Value Added Tax (VAT) and Social Security Contribution Levy (SSCL) reliefs cost Sri Lanka Rs. 636 billion in 2025, and the Finance Ministry warned that the true figure is likely to be higher, its Tax Expenditure Statement 2025/2026 showed. VAT reliefs rose 25.8% to Rs. 419 billion from Rs. 333 billion in 2024, and SSCL reliefs were Rs. 216 billion. Wholesale and retail received Rs. 188 billion in VAT relief and Rs. 54 billion in SSCL relief; VAT relief rose 17.2% to Rs. 243 billion in the first half of 2026.',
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
