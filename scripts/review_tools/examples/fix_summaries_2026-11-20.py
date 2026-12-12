import re, html, shutil
from pathlib import Path
D=Path('data/processed/reports/2026-11-20/window_1d')
f=D/'Daily Financial Sector News Brief 2026-11-20.html'
bak=D/'Daily Financial Sector News Brief 2026-11-20.html.before_summary_edit.bak'
if not bak.exists():
    shutil.copy2(f, bak)
p=bak.read_text(encoding='utf-8')
NEW={
 'NSB Group delivers':
  'National Savings Bank Group (NSB) reported net operating income up 5.4% to Rs. 75.3 billion for the nine months of 2026, with net interest income up 7.4% to Rs. 69.1 billion. Group profit before tax was Rs. 34.7 billion, broadly unchanged from Rs. 34.8 billion a year earlier, and profit after tax Rs. 20.7 billion. Loans grew 11.3% to Rs. 613 billion, deposits reached Rs. 1.6 trillion, total assets Rs. 1.92 trillion, and NSB contributed Rs. 32 billion to the Government in dividends, taxes and levies.',
 'Fitch upgrades 6, affirms 2':
  'Fitch Ratings upgraded the National Insurer Financial Strength ratings of six Sri Lankan insurers and affirmed two after recalibrating its Sri Lankan national rating scale following the sovereign upgrade. SLIC Life and SLIC General were upgraded to AA-(lka) from A+(lka); HNB Life, HNB General Insurance and People’s Insurance to A+(lka) from A(lka); and Co-operative Insurance to BB+(lka) from BB(lka). Continental Insurance Lanka was affirmed at A(lka) and the Construction Guarantee Fund at BB(lka), all with Stable outlooks.',
 'People’s Bank named':
  'People’s Bank was named Sri Lanka’s Best Digital Bank at the Euromoney Awards for Excellence 2026, recognising its digital transformation, technological innovation and inclusive, customer-centric banking. The bank began its digital transformation in 2015.',
 'Nations Trust Bank unveils':
  'Nations Trust Bank launched its festive season campaign, ‘A Season Wrapped in Joy with Nations Trust Bank Cards’, offering cardholders seasonal deals and privileges across shopping, dining, travel, entertainment and gifting.',
 'El Niño and food inflation':
  'An analysis of the 2015/16 El Niño episode finds that food prices drove much of the inflation response, with vegetable and fish prices rising after the dry spell had persisted for several months and rice and coconut prices rising later; coconut prices trended upward from December 2016. The author cautions that history points to pressure points rather than a forecast for the 2026/27 episode, and recommends monitoring rainfall forecasts alongside crop conditions.',
 'Listed company dividends':
  'Cash dividends paid by listed companies rose 12.5% to Rs. 213.2 billion by 19 November 2026, from Rs. 189.4 billion a year earlier, according to CT Smith Securities, although fewer dividends were paid (206 against 211). Dialog’s Rs. 33.1 billion drove the growth; excluding it, payouts rose 1%. CTC, ComBank, Sampath, Distilleries, HNB and Melstacorp followed Dialog as the top payers.',
 'CEB records Rs 39b loss':
  'The Ceylon Electricity Board (CEB), which recorded net profits of Rs. 57.63 billion in 2023 and Rs. 141.6 billion in 2024, made a net loss of Rs. 38.74 billion in 2025, figures presented to Parliament show: it earned Rs. 422.21 billion from electricity sales against expenditure of Rs. 486.28 billion. Low tariffs, high purchase costs and higher payments to rooftop solar producers were blamed.',
 'Govt. to evaluate BOI, SDP':
  'The Government has begun cost-benefit reviews of tax incentives granted to Board of Investment (BOI) Strategic Development Projects (SDPs) and Colombo Port City businesses, as corporate income tax reliefs for BOI enterprises rose 54% to Rs. 65 billion in 2024/25 from Rs. 42 billion, according to the Finance Ministry’s Tax Expenditure Statement 2025/2026. Exemptions for non-SDP BOI companies, nil the previous year, amounted to Rs. 53 billion.',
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
# Headline casing from before the quoted-title fix in writing.sentence_case.
for old,new in (('‘A season Wrapped in joy’','‘A Season Wrapped in Joy’'),):
    assert old in p or html.escape(old) in p, old
    p=p.replace(old,new).replace(html.escape(old),html.escape(new))
assert done==set(NEW), set(NEW)-done
f.write_text(p,encoding='utf-8')
print('summaries fixed',len(done))
