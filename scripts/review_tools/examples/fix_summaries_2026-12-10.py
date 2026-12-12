"""Record source-checked wording in the signed decisions before release QA (10 Dec 2026).

Every summary has at least 80 words (editor, 9 Dec 2026). These replace extracted text that opened
with a deck or caption, carried stray quotes or an attendance line, or left out the key figures.
The CBC Finance debenture article has 60 words; its extracted summary carries all of it.
"""
import csv
from pathlib import Path

DECISIONS = Path('data/processed/reports/2026-12-10/window_1d/news_material_editorial_decisions.csv')
MIN_WORDS = 80
SUMMARIES = {
    'CBSL eases entry rules for fintech sandbox':
        'The Central Bank of Sri Lanka has relaxed the entry conditions of its FinTech Regulatory Sandbox, first published in February 2020: developers can now apply to test their products without first securing a partnership with a licensed financial institution. A system audit is now required only at the live-testing stage, when applicants must submit an independent internal audit report or a third-party audit report on their system. The Central Bank also amended the framework’s addendum on anti-money laundering and countering the financing of terrorism, though its public notice did not specify those changes. The sandbox lets new financial products and services be tested under regulatory oversight.',
    'MSME push faces bank credit tightening':
        'HNB Managing Director and CEO Damith Pallewatte said banks may tighten credit over the next 12 months as lending expands with the 2027 Budget’s capital expenditure and MSME push, and that the expansion would raise borrowing costs. Speaking at an ACCA Sri Lanka webinar, he said Budget allocations alone do not guarantee successful projects, and banks must assess project readiness, payment arrangements and borrowers’ ability to repay before lending. The 2027 Budget allocates about Rs 67.7 billion for interest subsidies and refinancing, aimed at about Rs 174 billion of low-interest loans; in 2026, about Rs 54 billion supported roughly Rs 97 billion of lending.',
    'Best Private Bank 2026':
        'HNB PLC has been named Best Private Bank in Sri Lanka for 2026 at The Asian Banker’s Global Wealth and Society Awards in Shanghai, the first Sri Lankan bank to win the award, which recognises overall business performance in private banking. HNB Private Banking offers a three-tier proposition, the top tier by invitation only, through 26 dedicated spaces across the island, with a relationship manager for each client who draws on specialists in investment banking, insurance, tax and legal advisory. The Asian Banker has also named HNB Sri Lanka’s Best Retail Bank for the 16th time and Sri Lanka’s Strongest Bank in its TAB Global rankings.',
    'Evoke International':
        'Asia Asset Finance PLC has signed an MoU with Evoke International Limited to develop AAF Governance 360, a digital platform that brings governance, risk management and regulatory compliance into one place. Built on Evoke’s One Governance platform around the regulatory requirements that apply to the finance company, it introduces real-time controls and monitoring so that teams can identify emerging issues, assign responsibility and track corrective action before problems become breaches. AAF’s senior compliance manager said compliance has traditionally relied on reviews after the event. Evoke plans to offer One Governance to banks, insurers and other regulated financial institutions.',
    'relocates Matara':
        'CBC Finance PLC reopened its relocated Matara branch on 4 December, moving from No. 199 to an upgraded facility at No. 382, Dharmapala Mawatha, Nupe, Matara, to strengthen its presence in the Southern Province. The finance company, backed by Commercial Bank of Ceylon PLC and rated A+(lka) by Fitch Ratings, said the branch offers leasing for cars, SUVs, motorcycles, three-wheelers, light trucks and commercial vehicles, refinancing, fixed deposits and gold loans, with doorstep service and faster processing for regional entrepreneurs, agricultural and micro-enterprises and retail customers.',
    'Informal lenders charging 100%-400%':
        'Microfinance institutions and individual moneylenders are going door to door offering instant loans at 100% to 400% interest, a Department of Samurdhi Development survey presented to a parliamentary sub-committee has found. Samurdhi officers reached 92,454 of 134,750 targeted families in four Divisional Secretariat divisions (Thimbirigasyaya, Norwood, Welikanda and Koralaipattu South); 10,364 families, or 11.2%, had borrowed from microfinance institutions. The main proposal was to draft regulations under the Microfinance and Credit Regulatory Authority Bill urgently. Members also proposed banning doorstep lending and collection, confining loan transactions to Divisional Secretariat offices or other public places, and requiring loan agreements that state all terms and the total cost of borrowing.',
    'Labour Dept has no count of EPF employers':
        'The Labour Department has no recorded figure for the number of employers under its purview or those legally required to contribute to the Employees’ Provident Fund, its EPF Division said in reply to a Right to Information request by The Daily Morning, raising questions about how it monitors compliance. The Department is pursuing Rs 25.397 billion in outstanding contributions through instalment plans and legal action. As at 30 October it had recovered Rs 40.25 billion: Rs 32.073 billion in full and Rs 8.177 billion through instalments and court proceedings. A further Rs 8.477 billion is being settled in instalments, and legal action has been started to recover Rs 16.92 billion.',
    'Mercantile Investments powers ahead':
        'Mercantile Investments and Finance PLC’s profit after tax rose 75% to Rs 883 million in the six months to 30 September 2026, from Rs 504 million a year earlier, and profit before tax rose 97% to Rs 1.65 billion. Revenue grew 66% to Rs 11.24 billion and net interest income 53% to Rs 5.34 billion as a larger branch network expanded the loan book; net lending and receivables reached Rs 105 billion and gold loans Rs 22.54 billion. Customer deposits rose to Rs 68.28 billion, return on equity improved to 10.6% from 7.8%, and capital adequacy ratios stayed above CBSL requirements.',
    'unit trust industry':
        'An explainer on Sri Lanka’s unit trust industry says unit trusts are market-linked investments, not bank deposits: returns are not guaranteed and they are not covered by deposit insurance. Investors are protected by a separation of roles: the Managing Company makes investment decisions, an independent Trustee oversees the scheme, and a Custodian, which must be a licensed commercial bank, holds the assets, keeping them legally segregated from the manager’s. The Securities and Exchange Commission regulates the industry under the SEC Act No. 19 of 2021 and the Collective Investment Scheme Code of 2022, and since October 2025 money market funds must hold at least 90% of net assets in permissible money market instruments.',
    'T-Bill auction take up improves':
        'Treasury bill yields were unchanged at Wednesday’s weekly auction: 9.35% for the 91-day bill, 9.43% for the 182-day and 9.95% for the 364-day, extending nine weeks of broad stability apart from one auction at which all bids were rejected. The Public Debt Management Office sold Rs 16.92 billion of the Rs 60 billion offered, up from Rs 6.05 billion the week before: Rs 11.45 billion of 3-month bills, Rs 3.3 billion of 6-month and Rs 2.1 billion of 12-month bills. All three tenors remain available on tap. Details of a Rs 240 billion Treasury bond auction were also announced.',
    'Tourist arrivals in December near 50,000':
        'Sri Lanka received 49,470 foreign tourists in the first six days of December, according to the Sri Lanka Tourism Development Authority. India was the largest source with 15,031 visitors, nearly 30% of the total, followed by Russia with 3,952, the United Kingdom with 3,315, China with 2,929 and Australia with 2,604. Arrivals between 1 January and 6 December reached 2,132,313, led by India with 582,752 visitors, followed by the United Kingdom with 191,354, China with 139,214, Germany with 119,862 and Russia with 113,693.',
    'growth forecast to 4.3%, holds 2027':
        'The Asian Development Bank raised its forecast for Sri Lanka’s 2026 growth to 4.3% from 4%, citing stronger-than-expected industry-led growth in the first half, and held 2027 at 4% in its December Asian Development Outlook, saying elevated energy costs, weak tourism receipts and constrained external buffers would temper the recovery. Both forecasts are below the 5% growth recorded in 2025. Inflation forecasts are unchanged at 6% for 2026 and 5.2% for 2027, but the ADB said rising core inflation and the early-November fuel price increase tilt the risks upward. Sri Lanka’s 2026 forecast is the third-highest in South Asia, after India and Bhutan.',
    'ADB provides US$100 Mn':
        'Sri Lanka signed the Asian Development Bank’s US$100 million loan and US$2.5 million grant to commercialise agriculture at the General Treasury on 8 December. The package has a US$30 million policy-based loan for budget support, to be received as a single tranche because all pre-agreed policy actions are complete, and a US$70 million financial intermediation loan to be channelled as credit through 13 participating financial institutions. The five-year programme (2026–2031) targets financing for 670 agricultural SMEs and 3,000 smallholder farmers, with set shares for women, and the grant supports blended finance and partial credit guarantees for women entrepreneurs.',
    'Rs. 23.4 billion supplementary estimate':
        'Parliament’s Committee on Public Finance approved a Rs 23.403 billion supplementary estimate for 2026 on 8 December: Rs 7.72 billion for the Aswesuma welfare programme, Rs 7 billion for the Housing Development Finance Corporation (HDFC) Bank, Rs 7.376 billion to cover 2023 interest subsidies for the National Savings Bank and Rs 1.307 billion for a US grant to the Air Force. Officials said it would be financed by reallocating unused 2026 funds without exceeding the approved borrowing limit. The Committee also examined NSB’s 2023 losses, which officials attributed partly to the requirement to invest at least 60% of its deposits in government securities.',
}
short = {k: len(v.split()) for k, v in SUMMARIES.items() if len(v.split()) < MIN_WORDS}
assert not short, short


def main():
    with DECISIONS.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        columns = list(reader.fieldnames)
        rows = list(reader)
    if 'editorial_summary' not in columns:
        columns.append('editorial_summary')
    for headline, summary in SUMMARIES.items():
        matches = [row for row in rows if headline.casefold() in row['headline'].casefold()
                   and row['review_decision'] == 'INCLUDE' and not row['same_event_as']]
        if len(matches) != 1:
            raise ValueError(f'Expected one signed lead for {headline!r}, found {len(matches)}')
        matches[0]['editorial_summary'] = summary
    with DECISIONS.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    print(f'Recorded {len(SUMMARIES)} source-checked summaries.')


if __name__ == '__main__':
    main()
