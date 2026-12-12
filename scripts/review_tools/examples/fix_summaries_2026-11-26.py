import re, html, shutil
from pathlib import Path
D=Path('data/processed/reports/2026-11-26/window_1d')
f=D/'Daily Financial Sector News Brief 2026-11-26.html'
bak=D/'Daily Financial Sector News Brief 2026-11-26.html.before_summary_edit.bak'
if not bak.exists():
    shutil.copy2(f, bak)
p=bak.read_text(encoding='utf-8')
NEW={
 'Allianz reaches highest-ever brand value':
  'Allianz was named the world’s most valuable insurance brand for the eighth year running in Interbrand’s Best Global Brands 2026 ranking, with its brand value up 9% to a record $30.7 billion, 26th among all brands. The group reported a record operating profit of €9.4 billion in the first half of 2026.',
 'People’s Insurance delivers strong Q3':
  'People’s Insurance PLC reported 66% year-on-year growth in profit after tax for the third quarter of 2026, with gross written premium up 29%. Motor insurance, its largest line, grew 32% and non-motor business 21%.',
 'Sri Lanka’s microfinance sector opens doors':
  'Sri Lanka’s microfinance sector is ready for international investors, partners and expertise, Lanka Microfinance Network Chairman Danushka Udugama told the Global Microfinance Summit 2026 in London on 21-22 November. He pointed to the Microfinance and Credit Regulatory Authority Act, No. 9 of 2026, passed in March, as the single modern law the sector had lacked; Sri Lanka’s first domestic Orange Bond, channelling capital to women, is targeted for December 2026.',
 'Union Assurance Suwamaga marks World Diabetes Day':
  'Union Assurance marked World Diabetes Day on 14 November with free diabetes screenings at Kalutara Bodhiya under its Union Assurance Suwamaga CSR programme. Run with the Ministry of Health and the Diabetes Association of Sri Lanka since June 2024, the programme has reached over 28,000 people; close to 10% of those screened were found to be living with diabetes.',
 'Ambeon ties private placement':
  'Ambeon Capital PLC will go ahead with its proposed private placement only if its Rs. 4 billion Rights Issue is fully subscribed, and will offer the placement shares only to those who take up the Rights. An EGM on 22 December will approve the Rights Issue; Rights trading begins on 11 January and the acceptance deadline is 25 January 2027. Placement proceeds are earmarked solely for new equity investments, with none going to debt.',
 'Exports hit record $ 15.28 b':
  'Sri Lanka’s export earnings reached a record $15.28 billion in the first ten months of 2026, up 6.03% year-on-year, and October brought the highest monthly export revenue on record at over $1.62 billion, up 11.57% from a year earlier, though 8.69% below September. Merchandise exports rose 5.72% to $12.01 billion in January-October and services exports 7.2% to $3.26 billion. The Export Development Board has cut its 2026 target to $18.5 billion from $20 billion, citing weak tea and apparel demand.',
 'Sri Lanka rupee closes at 332.62/72':
  'Sri Lanka’s rupee closed at 332.62/72 to the US dollar spot on Wednesday, from 332.55/60 on Monday, while bond yields closed broadly steady, dealers said. A bond maturing on 01.08.2030 closed at 11.25/35 percent, down from 11.30/35 percent; one maturing on 15.10.2030 closed at 11.30/35 percent, up from 11.25/35 percent; and one maturing on 15.10.2034 closed at 12.10/20 percent, up from 12.05/15 percent.',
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
