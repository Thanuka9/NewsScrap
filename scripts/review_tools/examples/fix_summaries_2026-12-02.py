import re, html, shutil
from pathlib import Path
D=Path('data/processed/reports/2026-12-02/window_1d')
f=D/'Daily Financial Sector News Brief 2026-12-02.html'
bak=D/'Daily Financial Sector News Brief 2026-12-02.html.before_summary_edit.bak'
if not bak.exists():
    shutil.copy2(f, bak)
p=bak.read_text(encoding='utf-8')
NEW={
 'Amana Bank signs MoU with Wayamba':
  'Amana Bank PLC signed a Memorandum of Understanding with Wayamba University of Sri Lanka on 18 November to strengthen ties between banking and higher education through knowledge sharing, professional development and practical industry exposure for students.',
 'ComBank property arm Commercial Development appoints':
  'Commercial Development Company PLC, Commercial Bank of Ceylon’s property subsidiary, has appointed Prasanna Indrajith, the Bank’s Chief Financial Officer, to its Board as a Non-Executive Non-Independent Director.',
 'Ceylon Guardian Investment Trust appoints':
  'Ceylon Guardian Investment Trust PLC has appointed Sumith Perera, Director and Head of Portfolio Management at Guardian Fund Management, to its Board as an Executive Director. He has more than 21 years of experience in equity and fixed income asset management.',
 'People’s Bank reviving businesses':
  'People’s Bank’s Business Revival Unit helps viable businesses facing financial and operational difficulties return to sustainable operations through tailored financial and non-financial solutions, going beyond conventional loan recovery, its Assistant General Manager Madhawa Kanakka Hewage said in an interview. The unit monitors customers through early warning signals to identify risks early.',
 'CSE ends in red for fourth straight session':
  'The Colombo stock market fell for a fourth straight session on Tuesday: the ASPI ended down 0.13%, or 27.84 points, at 21,088.18, while the S&P SL20 rose 0.22%, or 13 points, to 6,003.29. Turnover was over Rs. 1 billion on about 72.6 million shares, and foreign investors were net sellers of Rs. 91.6 million.',
 'November tourist arrivals hit record high':
  'Sri Lanka received a record 220,539 tourists in November, 3.59% above the previous November high of 212,906 a year earlier and the first month above 200,000 since February 2026, SLTDA data showed. Arrivals so far this year topped 2.08 million, marginally behind 2025; India remained the largest source market, followed by Russia and the UK.',
 'Excise beats Rs. 245 b 2026 revenue target':
  'The Excise Department collected Rs. 253.7 billion by 30 November, beating its full-year 2026 target of Rs. 245 billion a month early, the first time it has met its annual target this early. It also beat its target in 2025, collecting a record Rs. 272 billion against Rs. 245 billion.',
 'Government to remove rice import levy':
  'The Cabinet has approved submitting to Parliament two regulations revising the Special Commodity Levy on imported food items, including removing the Rs. 65 per kilogram levy on imports of specified rice varieties and raising the levy on sugar.',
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
