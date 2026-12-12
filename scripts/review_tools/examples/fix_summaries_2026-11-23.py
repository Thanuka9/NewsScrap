import re, html, shutil
from pathlib import Path
D=Path('data/processed/reports/2026-11-23/window_1d')
f=D/'Daily Financial Sector News Brief 2026-11-23.html'
bak=D/'Daily Financial Sector News Brief 2026-11-23.html.before_summary_edit.bak'
if not bak.exists():
    shutil.copy2(f, bak)
p=bak.read_text(encoding='utf-8')
NEW={
 'CBSL defends raising key rates':
  'The Central Bank of Sri Lanka defended raising its Overnight Policy Rate by 25 basis points to 9%, the highest since July 2024 and its second hike this year after 100 basis points in May, saying it would anchor expectations as headline inflation heads for 9% by end-November. The Statutory Reserve Ratio rise from a record-low 2% to 3% will drain about Rs. 150 billion of some Rs. 450 billion of excess liquidity; the Governor said easing can resume once inflation is clearly on a downward path.',
 'Fitch assigns Asia Asset Finance':
  'Fitch Ratings assigned final national ratings to two proposed debenture issues of Asia Asset Finance PLC (A+(lka)/Stable): ‘A+(lka)’ for up to Rs. 2 billion of senior unsecured debentures and ‘A-(lka)’ for up to Rs. 3 billion of five-year subordinated listed debentures, which will strengthen Tier 2 capital. Proceeds will support loan-book expansion.',
 'Cargills Bank-Mastercard introduce':
  'Cargills Bank, with Mastercard, launched Sri Lanka’s first ocean plastic debit card, made from recycled ocean-bound plastic sourced from the Indian Ocean region.',
 'Innovation from within: Asia Asset Finance':
  'Asia Asset Finance developed an in-house HR platform, HR Legend, in four months, combining attendance, leave, approvals and KPI tracking on a mobile interface; the company estimates Rs. 30 million in cost avoidance.',
 'EPF changes and labour reforms':
  'The Government is working on amendments to the Employees’ Provident Fund (EPF) Act and new labour laws, and discussions with trade unions have included a pension option, housing benefits and medical insurance through the fund, although formal talks on a private-sector pension scheme have not begun. Unions want safeguards over the management of the fund and workers’ rights; the Deputy Minister of Labour said the proposals are still at the planning stage.',
 'CRIB expands credit information':
  'The Credit Information Bureau of Sri Lanka (CRIB) has onboarded four licensed microfinance companies as designated lending institutions following a gazette notification: Berendina Micro Investments, Lak Jaya Micro Finance, Dumbara Micro Credit and Sejaya Micro Credit.',
 'Secondary Bond market yields close higher':
  'Secondary bond market yields rose at the end of the week to 20 November after the Central Bank raised the Overnight Policy Rate by 25 basis points and announced a 1-percentage-point rise in the Statutory Reserve Ratio, reversing earlier gains. Treasury bill yields held steady at the auction, surplus liquidity stayed above Rs. 440 billion, and foreign holdings of rupee Treasuries declined for a fifth straight week.',
 'Why revenue dip amidst rising tourist arrivals':
  'Tourist arrivals are expected to reach an all-time high of about 2.4 million in 2026, but tourism earnings have not kept pace because estimated spending per tourist has fallen. The analysis attributes much of the drop to SLTDA’s revised estimates of average stay and daily spending from August 2025, which give lower but more accurate figures, alongside a weaker rupee.',
 'Sri Lanka sells extra Rs1.7bn Treasury bills':
  'Sri Lanka sold an extra Rs. 1,732 million of Treasury bills on tap after the weekly auction, a 6-month bill at 9.43% and a 12-month bill at 9.95%, bringing the week’s sales to Rs. 81.928 billion against Rs. 90 billion offered.',
 'Illicit cigarettes cost':
  'Illicit cigarettes cost the Government an estimated Rs. 29.5 billion in lost tax revenue in 2025, equal to 17% of the legal industry’s direct tax contribution, even as their market share fell to 20%, according to an Oxford Economics report commissioned by Ceylon Tobacco Company. The legal cigarette value chain paid Rs. 181 billion in taxes, 3.6% of Government tax revenue.',
 'Govt. cancels Sinopec deal':
  'The Government has cancelled the $ 3.7 billion Sinopec oil refinery project in Hambantota after the developers demanded that 40% of local supply be reserved for them, which the Cabinet-appointed negotiation committee said would have compromised the country’s energy needs. The Government also intends to restore the Sapugaskanda refinery.',
 'SL can avoid global market borrowing':
  'Sri Lanka can meet its financing needs without borrowing in international capital markets until 2032, Verité Research Executive Director Dr. Nishan de Mel said, citing the think tank’s latest analysis; he called the debate on whether the country needs another IMF programme a “red herring”.',
 'Colombo Port City grants rule-based incentives':
  'Colombo Port City grants tax exemptions and investment incentives under an eligibility-based system set out in the Regulations No. 1 of 2025 on Businesses of Strategic Importance, which replaced the 2023 regulations after their 24-month term expired, with incentives tied to investment, performance and national economic impact.',
 'Rewriting the rules of PPPs':
  'The Public-Private Partnership Bill, gazetted on 10 November, seeks to overhaul how Sri Lanka identifies, assesses, procures and governs long-term infrastructure and public service partnerships, replacing a patchwork of policy circulars, Cabinet memoranda and procurement rules; unsolicited proposals face a strict filtering mechanism under Section 50.',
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
