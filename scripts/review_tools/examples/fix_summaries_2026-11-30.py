import re, html, shutil
from pathlib import Path
D=Path('data/processed/reports/2026-11-30/window_1d')
f=D/'Daily Financial Sector News Brief 2026-11-30.html'
bak=D/'Daily Financial Sector News Brief 2026-11-30.html.before_summary_edit.bak'
if not bak.exists():
    shutil.copy2(f, bak)
p=bak.read_text(encoding='utf-8')
NEW={
 'Don’t squander stability':
  '“Sri Lanka has paid a very high price to restore stability. We must not squander that achievement,” Central Bank Senior Deputy Governor Dr. Chandranath Amarasekara told the Sri Lanka Economic Association conference on 21 November, saying the discipline that ended the crisis must outlast it as the focus turns to growth. He said reforms made under pressure must become permanent, that monetary discipline cannot indefinitely make up for fiscal discipline, and that the Central Bank tightened policy further to stop inflation expectations de-anchoring. He noted his views were not necessarily those of the Central Bank.',
 'RDB posts 47.4% PAT growth':
  'Regional Development Bank (RDB) increased profit after tax 47.4% to Rs. 2.39 billion in the nine months to 30 September 2026, and profit before tax 34.2% to Rs. 4.66 billion. Net interest income rose 15.9% to Rs. 19.68 billion and net fee income 88.1% to Rs. 1.23 billion. Total assets reached Rs. 394.56 billion, loans Rs. 308.11 billion and deposits Rs. 314 billion, while the net Stage 3 impaired loans ratio improved to 3.12% from 4.06% at end-2025.',
 'FBI, Russia turn spotlight on SL':
  'The US FBI and Russia’s Prosecutor General have both engaged Sri Lankan authorities on transnational crime, particularly cybercrime, financial fraud, corruption and the recovery of criminal assets, amid concern that Sri Lanka is a base for foreign cyber-scam syndicates. An FBI team ended its Colombo mission on 22 November; Russian Prosecutor General Aleksandr Gutsan’s visit on 25-27 November produced four cooperation agreements, including an MoU with the Attorney General’s Department on mutual legal assistance, electronic evidence and tracing criminal assets.',
 'Sri Lanka CERT warns of global website':
  'Sri Lanka CERT has urged organisations to strengthen website security after a global software supply-chain attack, identified on 16 November, affected 178 organisations worldwide. Malicious JavaScript injected into legitimate website scripts could let attackers steal visitors’ information; organisations using externally hosted script services were told to check whether their accounts were affected.',
 'Suspect arrested over Rs. 1 Mn bank fraud':
  'A 25-year-old man has been arrested over the alleged theft of Rs. 1 million from a bank account using a fraudulent website made to look like a private bank’s official site, police said. The suspect allegedly obtained the victim’s login credentials through the fake site and transferred the money. He was arrested on 26 November after a complaint to the Wariyapola Computer Crime Investigation Division, which is investigating further.',
 'ComBank brings global and local perspectives':
  'Commercial Bank of Ceylon held its third annual Economic Summit on 20 November in Colombo, themed ‘Anchoring Local Stability in a Changing Global Order’, for about 450 business leaders and finance professionals. Bloomberg South Asia economist Ankur Shukla and Nomura economist Dr. Aurodeep Nandi discussed interest rate and exchange rate trends, sovereign debt and emerging-market risks shaping businesses’ plans for 2027.',
 'Seylan Bank and ADB partner':
  'Seylan Bank PLC has joined the Asian Development Bank’s Trade and Supply Chain Finance Program, under which ADB provides trade credit guarantees to participating banks. The ADB risk cover will let Seylan Bank extend trade finance to more Sri Lankan importers and exporters, particularly SMEs.',
 'Softlogic Finance launches SF Connect':
  'Softlogic Finance PLC launched SF Connect, a mobile app that lets customers open and manage fixed deposits from their phones without visiting a branch. The app was launched on 26 November.',
 'Sri Lanka’s risk is external, not fiscal':
  'Standard Chartered’s Sri Lanka CEO Bingumal Thewarathanthri said the country’s main test after the IMF programme is no longer fiscal discipline but whether it can ride out a prolonged West Asia crisis that keeps its energy import bill high and its reserves under pressure. He urged Sri Lanka to stop relying on outside agencies to anchor fiscal policy, citing Korea and India, and said pending investor protection, PPP, Customs and labour reforms were good enough.',
 'Treasury rejects high-rate T-Bills':
  'The Treasury rejected all bids at the 26 November Treasury bill auction, the first time since October 2018, in a signal that it will resist rising domestic borrowing costs, Treasury Secretary Dr. Harshana Suriyapperuma said. “Rising interest rates will hamper growth and the stimulus the economy needs,” he said, warning that higher rates could absorb the benefits of Budget tax relief for businesses. The interest burden has fallen from about 80% to 40% of revenue and average debt maturity has risen from six to eight years.',
 'Treasury waiting for ‘opportune moment’':
  'Sri Lanka has begun preparing a return to international capital markets to help meet next year’s foreign borrowing needs of about $2 billion, Treasury Secretary Dr. Harshana Suriyapperuma said, but the timing, amount, method and terms are undecided while US interest rates stay high. “The journey has already begun and we are waiting for the opportune moment to access the market,” he said. The Treasury will first count export earnings, remittances and tourism receipts, and is also looking at multilateral lenders, green financing and credit enhancement.',
 'S&P upgrades Sri Lanka':
  'S&P Global Ratings upgraded Sri Lanka’s long-term sovereign credit ratings to ‘B-’ from ‘CCC+’, with a stable outlook, and its short-term ratings to ‘B’ from ‘C’, saying the country’s willingness and capacity to repay debt is less vulnerable to unfavourable external financing conditions and a default over the next two years is unlikely. It expects the economy to stay resilient despite disruptions to the global energy market, but warned that the Middle East conflict and El Nino could weigh on growth and that Budget 2027 relief will widen the fiscal deficit. Renewed funding or liquidity stress could lead to a downgrade.',
 'Rupee weakens further against US Dollar':
  'The Sri Lankan rupee weakened further against the US dollar on Friday, 27 November: the Central Bank’s dollar buying rate rose to Rs. 328.51 from Rs. 328.25 and the selling rate to Rs. 337.44 from Rs. 337.16. In the market the rupee was quoted at 332.90/95 to the dollar spot, from 332.80/333.10 the previous day.',
 '2027 Budget stretched to limit':
  'Interest payments and salaries will take 43% and 35% of the Government’s 2027 revenue, Finance Deputy Minister Dr. Anil Jayantha Fernando said, replying to public sector groups who say the Budget short-changed them. Of the Rs. 6.2 trillion expected in 2027, Rs. 2.6 trillion will go to interest and Rs. 2.2 trillion to salaries, each more than the Rs. 2 trillion allocated for capital investment. Public employees will get a rise of about 30% in basic salary on 1 January 2027.',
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
