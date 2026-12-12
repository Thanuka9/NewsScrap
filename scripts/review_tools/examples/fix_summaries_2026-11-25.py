import re, html, shutil
from pathlib import Path
D=Path('data/processed/reports/2026-11-25/window_1d')
f=D/'Daily Financial Sector News Brief 2026-11-25.html'
bak=D/'Daily Financial Sector News Brief 2026-11-25.html.before_summary_edit.bak'
if not bak.exists():
    shutil.copy2(f, bak)
p=bak.read_text(encoding='utf-8')
NEW={
 'SRR hike to cost banks':
  'The Central Bank’s rise in the Statutory Reserve Ratio will cost banks an estimated Rs. 12 billion a year in forgone interest and may signal stepped-up dollar purchases by the Central Bank, First Capital Research said. Excess liquidity is at a record above Rs. 475 billion and is expected to ease to Rs. 200-300 billion by year-end; it is the first SRR change since August 2023 and the first increase since September 2021, and the Central Bank bought a net $1.73 billion from the market up to end-October.',
 'DFCC Bank launches Christmas Card Campaign':
  'DFCC Bank launched its Christmas 2026 card campaign, offering DFCC cardholders savings of up to 70% at selected merchants, cashback of up to 3% on eligible transactions and 0% easy payment plans at partner merchants.',
 'Card fraud victims foot the bill':
  'Sri Lankan cardholders defrauded abroad can be left to carry the loss until they report it, even when their bank’s own systems catch the fraud within minutes, while regulators elsewhere in the region shift card fraud losses onto banks, Mirror Business reports. One cardholder lost Rs. 430,000 on a Hong Kong tap transaction while in Malaysia; fraud complaints are up 80%, and FINAP CEO Dr. Kutila Pinto urged the Sri Lankan regulator to follow India’s lead.',
 'ComBank cards bring festive savings':
  'Commercial Bank of Ceylon is offering its credit and debit cardholders discounts of up to 60% at more than 680 merchant outlets islandwide in its seasonal card promotion.',
 'HNB Life celebrates multiple wins':
  'HNB Life PLC had seven members of its team honoured for excellence in sales and sales support at the National Sales Awards 2026.',
 'Iconic Trust sells Rs. 1.2 b stake in Sierra Cables':
  'Iconic Trust Ltd. sold 34 million Sierra Cables PLC shares, 6.33% of the company, for Rs. 1.2 billion on 17 November at a weighted average of Rs. 36.03 a share, cutting its holding to 24.11% and lifting the cable maker’s public holding to 49.72% from 43.39%. Two Sierra directors also sit on the Iconic Trust board.',
 'Tokyo Cement strengthens market position':
  'Tokyo Cement Group posted turnover of Rs. 20.9 billion for the quarter ended 30 September 2026, up 28% from Rs. 16.3 billion a year earlier, but profit after tax fell to Rs. 870 million from Rs. 1 billion as elevated raw material costs and currency volatility kept profitability under pressure.',
 'IRD’s Rs. 500,000 cash rule':
  'Individuals and companies that pay Rs. 500,000 or more in cash outside approved banking channels cannot deduct those payments and can face sharply higher tax bills, KPMG Sri Lanka’s Suresh Perera said, clarifying recent television comments by the Inland Revenue Commissioner. A Rs. 1 million cash expense adds Rs. 300,000 to the tax bill at the 30% rate; splitting payments to stay under the limit is not allowed, while cash deposited into the payee’s account remains valid. Budget 2027 tightens the rule.',
 'SL, Thailand move to advance FTA':
  'Prime Minister Dr. Harini Amarasuriya and Thailand’s Deputy Prime Minister and Foreign Minister Sihasak Phuangketkeow discussed advancing the Sri Lanka–Thailand Free Trade Agreement to boost bilateral trade and market access, at Temple Trees on 23 November. They also noted the 22 November agreement on 30-day visa-free entry for ordinary passport holders, and Thai investors were invited to Expo Sri Lanka in January 2027.',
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
