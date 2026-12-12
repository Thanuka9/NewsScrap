import re, html, shutil
from pathlib import Path
D=Path('data/processed/reports/2026-12-01/window_1d')
f=D/'Daily Financial Sector News Brief 2026-12-01.html'
bak=D/'Daily Financial Sector News Brief 2026-12-01.html.before_summary_edit.bak'
if not bak.exists():
    shutil.copy2(f, bak)
p=bak.read_text(encoding='utf-8')
NEW={
 'HNB Accept wins Financial Inclusion Award':
  'Hatton National Bank’s HNB Accept, which lets micro and small businesses, home-based entrepreneurs and freelancers accept digital card payments, won the Financial Inclusion Award at the Sri Lanka FinTech Festival Awards 2026. HNB said it is the world’s first implementation of Visa Accept integrated within a banking app.',
 'Sampath Bank leads discourse':
  'Sampath Bank’s Economic Forum 2026, themed ‘The Great Reordering’, brought Central Bank Governor Dr. Nandalal Weerasinghe and IMF Resident Representative Dr. Martha Tesfaye Woldemichael together with economists and business leaders to discuss how Sri Lanka can preserve the gains of stabilisation while building conditions for investment and growth. Opening the forum, director Hiran Cabraal noted growth of 5% in 2024 and 2025 and public debt falling from 125.8% of GDP in 2022 to 101.1% in 2025, but warned that sustaining the gains requires continued discipline and reform.',
 'Seylan Bank partners with Play.Book':
  'Seylan Bank PLC is now the exclusive banking partner of Play.Book, Sri Lanka’s largest sports venue booking platform. From 1 November, Seylan credit cardholders get 10% off eligible bookings made through the app and debit cardholders 5%.',
 'Top 5% corner 39% of home loans':
  'The top 5% of borrowers, about 9,000 people, took 39% of the value of housing loans granted in 2025, more than the 35% shared by the bottom 80%, JB Securities CEO and Advocata Chairman Murtaza Jafferjee told an Institute of Bankers seminar. Luxury condominium projects, including Port City, enjoy tax holidays of up to 25 years while affordable housing gets no fiscal support, and Colombo apartment prices equal 47.7 years of family income, the highest of 32 cities.',
 'Jafferjee calls for housing finance overhaul':
  'JB Securities CEO and Advocata Institute Chairman Murtaza Jafferjee called for an overhaul of housing finance, including a mortgage guarantee institution, a securitisation market, EPF reforms to channel pension savings into mortgages and tax incentives for first-time buyers, at the Institute of Bankers’ Future of Finance seminar. Housing loans are only about 9.1% of commercial bank credit, against 20% in Southeast Asia and 50% in Australia; he said a functioning housing finance market could add at least 1% to growth.',
 'Rs 25.4 b in EPF arrears':
  'The Labour Department is to recover Rs. 25.4 billion in Employees’ Provident Fund (EPF) arrears through instalment plans and legal action, Deputy Labour Minister Mahinda Jayasinghe told Parliament: Rs. 8.48 billion through payment plans and Rs. 16.92 billion through legal action. Some 74,793 State and private entities have defaulted on contributions since 2015, and Rs. 40.25 billion has already been recovered.',
 'UB Finance opens new Nittambuwa branch':
  'UB Finance PLC, a subsidiary of Union Bank, opened a new branch on Kandy Road, Nittambuwa.',
 'SEC reprimands Richard Pieris Securities':
  'Richard Pieris Securities (Pvt) Ltd, the stockbroking arm of the Richard Pieris Group, has been reprimanded by the Securities and Exchange Commission (SEC) over anti-money laundering compliance lapses, its second regulatory setback in just over three months. The SEC found breaches of 14 of the Financial Intelligence Unit’s Know Your Customer and Customer Due Diligence rules after on-site inspections.',
 'Vehicle imports continue slide':
  'Vehicle imports fell to $157 million in October, their lowest monthly level this year and 39.8% below October 2025, down from $188 million in September and a $250 million peak in May, Central Bank data showed. January-October imports reached $2.03 billion, close to the 2025 full-year total of $2.05 billion. The Central Bank links the slowdown to tighter loan-to-value rules and a Government import surcharge; fewer letters of credit point to lower imports ahead.',
 'November tourist arrivals hold level':
  'Sri Lanka received 156,627 tourists in the first 22 days of November, just 12 fewer than a year earlier, as a pickup in the second and third weeks offset a slow start, while India’s share of arrivals rose to 30%, SLTDA data showed. Beating last year’s record of 2.36 million requires arrivals to rise 9% over the rest of the year.',
 'Sinopec and Lanka IOC slash fuel prices':
  'Sinopec and Lanka IOC cut retail fuel prices from midnight on 30 November, following CPC’s petrol cut. Sinopec reduced Octane 92 petrol by Rs. 10 a litre to Rs. 414 and Super Diesel by Rs. 30 to Rs. 570.',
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
