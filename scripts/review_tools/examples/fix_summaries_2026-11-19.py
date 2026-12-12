import re, html, shutil
from pathlib import Path
D=Path('data/processed/reports/2026-11-19/window_1d')
f=D/'Daily Financial Sector News Brief 2026-11-19.html'
bak=D/'Daily Financial Sector News Brief 2026-11-19.html.before_summary_edit.bak'
if not bak.exists():
    shutil.copy2(f, bak)
p=bak.read_text(encoding='utf-8')
NEW={
 'Tax credit lifts DFCC':
  'DFCC Bank PLC’s third-quarter profit attributable to shareholders rose 23% to Rs. 3.38 billion only because of an income tax credit: group profit before tax fell 23% to Rs. 3.33 billion in the three months ended 30 September 2026, with a Rs. 98.7 million tax credit against a Rs. 1.52 billion charge a year earlier. Net interest income rose 11% to Rs. 8.66 billion, but a Rs. 591 million trading loss, against a Rs. 1.17 billion gain, cut total operating income by 8% to Rs. 10.72 billion.',
 'Sri Lanka regulator updates list of authorised deposit-taking':
  'The Central Bank of Sri Lanka published its updated list of 60 financial institutions authorised to accept deposits from the public as at 30 September: 24 licensed commercial banks, 6 licensed specialised banks and 30 finance companies. It reiterated restrictions on two: Sri Lanka Savings Bank, which is being absorbed by the National Savings Bank and must halt new deposits and rollovers, and Janashakthi Finance PLC, which faces a deposit cap and lending limits because of capital shortfalls. Deposits at licensed institutions are insured up to Rs. 1.1 million per depositor.',
 'BOC goes live with Aurionpro':
  'Aurionpro Solutions Ltd. announced the go-live of its iCashpro cash management platform at Bank of Ceylon, Sri Lanka’s largest state-owned commercial bank. The first phase brings payments and bulk payment processing, LPOPP-based collections, account services, virtual account management and escrow onto one platform for corporate, SME and Government clients.',
 'ComBank makes history':
  'Commercial Bank of Ceylon has become the only Sri Lankan institution ranked by The Nilson Report, securing a top-50 position among the largest debit card issuers in the Asia-Pacific region by 2025 debit card spend. The volume came from a portfolio of 3.799 million debit cards, with an average annual purchase value of US$ 314 (Rs. 104,562) per card.',
 'Budget channels Rs. 174 b':
  'Budget 2027 makes banks the main channel for Government-backed credit, allocating Rs. 67.7 billion for interest subsidies and refinancing to support Rs. 174 billion of concessionary loans, up from Rs. 97.1 billion. Analysts see gains for banks with SME networks but flag MSME asset quality and fixed low lending rates as risks; the Microfinance and Credit Regulatory Authority will be set up in 2027 and a Finance Business Act will tighten oversight of finance companies.',
 'Sarvodaya Development Finance records':
  'Sarvodaya Development Finance PLC (SDF) recorded a profit before tax of Rs. 964.92 million for the six months ended 30 September 2026, up 24.5% year on year, with profit after tax up 22.3% to Rs. 416.47 million. Gross income increased 39% to Rs. 3.99 billion and net interest income grew 29.1% to Rs. 2.10 billion.',
 'Softlogic Life puts Sri Lanka on the map':
  'Softlogic Life won both “Digital Insurer of the Year” and “Technology and AI Initiative of the Year” at the 30th Asia Insurance Industry Awards (AIIA) 2026 in Singapore on 2 November. In 2025 all its proposals were processed digitally, and its InstaClaim service now processes about 40% of claims through AI, cutting turnaround from about a day to one or two minutes.',
 'AIA shines at 17th National Forum':
  'AIA Insurance Lanka’s wealth planners received national recognition at the National Forum for Life Insurance Advisors (NAFLIA) Life Insurance Industry Sales Awards, organised by the Insurance Association of Sri Lanka (IASL).',
 'Above-band inflation prompts call':
  'The Treasury and the Central Bank of Sri Lanka should fight inflation jointly through a fortnightly coordination mechanism, as monetary policy alone cannot bring prices back under the 7% ceiling without pushing the economy into contraction, former CBSL Deputy Governor Dr. W.A. Wijewardena said at the CMA Sri Lanka Budget Highlights 2027 forum. He proposed that the Coordination Council under the Central Bank of Sri Lanka Act of 2023, chaired by the Governor with the Treasury Secretary as a member and now required to meet quarterly, be convened every two weeks.',
 'SLT Group PAT surges':
  'The SLT Group reported consolidated profit after tax of Rs. 10.3 billion for the nine months ended 30 September 2026, up 59.4% from Rs. 6.5 billion, with third-quarter profit up 69.3%. Group revenue rose 11.1% to Rs. 94 billion on broadband demand, operating profit rose 31.4% to Rs. 15.5 billion, and the Group’s US dollar reserves lifted foreign exchange gains to Rs. 755 million.',
 'Lanka Ashok Leyland reports':
  'Lanka Ashok Leyland PLC (LAL) recorded revenue of Rs. 13.76 billion for the six months ended 30 September 2026, up 78% from Rs. 7.75 billion a year earlier, as revenue from new vehicle sales rose 86% to Rs. 12.61 billion.',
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
