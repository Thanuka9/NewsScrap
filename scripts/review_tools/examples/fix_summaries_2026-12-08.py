"""Record source-checked wording in the signed decisions before release QA (8 Dec 2026)."""
import csv
from pathlib import Path

DECISIONS = Path('data/processed/reports/2026-12-08/window_1d/news_material_editorial_decisions.csv')
SUMMARIES = {
    'FinLit Quiz Contest':
        'Hardy College of Technology, Ampara, won the Central Bank of Sri Lanka’s FinLit Quiz Contest 2026, a financial literacy competition held at the Ampara District Secretariat. Eight teams from higher education institutions in the Eastern Province took part, and members of the CBSL Board of Directors attended.',
    'HNB Life’s Fitch rating upgraded':
        'Fitch Ratings upgraded HNB Life PLC’s National Insurer Financial Strength Rating to A+(lka) from A(lka), with a stable outlook, citing its business profile, profitability and capital. HNB Life was the sixth-largest life insurer in 2025, with an 8.6% share of gross written premium; its premiums grew by an average of 30% a year in 2023-2025 and its capital adequacy ratio stayed above 250%.',
    'IMF reveals NDB capital hit':
        'The IMF’s 2026 Article IV staff report said National Development Bank’s capital ratio fell to 15.3% at end-June from 15.9% before the Rs. 13.6 billion internal fraud was disclosed in April, and that deposit withdrawals after the disclosure were only partly reversed. CBSL spot examinations of the banks through which the stolen funds were routed found weaknesses in internal controls, fraud-risk management, customer due diligence, transaction monitoring and suspicious-transaction reporting; the report did not name the banks. The IMF asked CBSL to ensure timely, independently validated remediation at NDB and the other affected banks.',
    'housing bank takeovers must not pass weaknesses':
        'The IMF’s staff report said the proposed absorption of the two state housing banks, HDFC Bank by Bank of Ceylon and the State Mortgage and Investment Bank by People’s Bank, needs strong governance, comprehensive due diligence and adequate capital so that unresolved weaknesses are not passed to the larger banks. Each bank is under 2% of its acquirer’s assets. In their memorandum to the IMF, the authorities said CBSL may provide time-bound forbearance if needed to complete the transfers, which the Cabinet approved in November 2025.',
    'BOC seeks to unlock':
        'Bank of Ceylon, the Platinum Partner of the 28th Presidential Export Awards, has made expanding its exporter customer base a priority in its 2027 corporate plan. Its BOC Export Circle unit combines financing, trade-finance expertise and business advisory services, Senior Deputy General Manager M. R. N. Rohana Kumara said in an interview.',
    'Add Happy to Christmas with HNB':
        'HNB launched a Christmas campaign for its credit and debit cardholders, offering discounts of up to 70% at more than 300 merchant partners. The campaign runs from 15 November to 31 December and includes instalment plans and balance transfer facilities.',
    'Sampath Bank Private Banking partners Mercedes-Benz Fashion Week':
        'Sampath Bank Private Banking hosted clients at Mercedes-Benz Fashion Week Sri Lanka 2026 at City of Dreams, Colombo, as the event’s official banking partner. The 2026 edition was the second year of a three-year partnership.',
    'Alliance Finance and Micro Cars':
        'Alliance Finance Company PLC signed a memorandum of understanding with Micro Cars Ltd to offer vehicle leasing and discounts across the MG vehicle range, with competitive leasing rates and flexible financing.',
    'Allianz Lanka brings together industry leaders':
        'Allianz Insurance Lanka hosted an executive breakfast dialogue on organisational resilience and the changing risk landscape for business leaders, policymakers, regulators and industry experts. German Ambassador Dr. Felix Neumann was the chief guest.',
    'Bond market starts week on slow note':
        'Secondary bond market yields traded mixed on Monday and two-way quotes ended broadly steady, with activity subdued ahead of the Treasury bond auction. The 15.03.28 maturity traded at 10.60%, the 15.09.29 at 11% and the 15.08.36 at 12.42%-12.45%. Net money market liquidity stood at a surplus of Rs. 395.29 billion.',
    'inflation most volatile among 34 inflation targeters':
        'The IMF’s staff report put the standard deviation of Sri Lanka’s headline inflation over 2011-2025 at 13.1 percentage points, the highest among 34 inflation-targeting economies (Ghana 10.3, Moldova 6.9; India, Thailand, Indonesia and the Philippines 1.8-2.4). Food inflation was also the most volatile, at 17.7 points. Since flexible inflation targeting began in October 2023, inflation was below the 3% lower bound about 75% of the time; the IMF backs keeping the 5% target and urges CBSL to build a record of low, stable inflation.',
    'Budget slips to Rs. 78.6 b deficit':
        'The Government’s Budget returned to a deficit of Rs. 78.6 billion in January-October 2026 after a Rs. 100.9 billion shortfall in October erased the surplus to September; the deficit a year earlier was Rs. 455.8 billion. Revenue excluding grants rose 16% to Rs. 5,027.4 billion, while October revenue fell 15.1% to Rs. 432.5 billion. The primary surplus was Rs. 1,919 billion, and expenditure stood at 67.7% of the annual provision.',
    'Policy uncertainty, red tape outweigh tax breaks':
        'The IMF said policy uncertainty, weak governance and cumbersome regulation, rather than tax levels, hold back foreign direct investment in Sri Lanka despite large tax incentives. It projects net FDI of $1.03 billion in 2026, rising to $1.45 billion (1.1% of GDP) by 2030, and said of the 2027 Budget’s 200% accelerated capital allowance that “taxes are not the key bottleneck highlighted by investors.”',
    'President orders islandwide Economic Census, first in over a decade':
        'President Anura Kumara Dissanayake has ordered an islandwide Economic Census of agriculture, industry, trade and services in 2026 and 2027, by Extraordinary Gazette under the Census Ordinance. It will be the second such census; the first, in 2013/14, counted about 1.02 million establishments in industry, trade and services employing about 3 million people.',
    'Only 35,054 companies disclosed real owners':
        'Only 35,054 companies had disclosed their beneficial owners to the Registrar of Companies by the end-September deadline, about one in six registered companies, according to the authorities’ memorandum to the IMF. Staff shortages at the Registrar delayed verification, so the IMF structural benchmark to verify 80% of filings by end-September was met only in October. The register was launched in March 2026 under the Companies (Amendment) Act; defaulters face fines of up to Rs. 1 million.',
    'Customs outperforms revenue goal':
        'Sri Lanka Customs exceeded its monthly revenue target for the 11th consecutive month in November, by 7.5%. Revenue for January-November reached Rs. 2,454.1 billion, about 12.8% more than a year earlier and 25.6% above the cumulative target.',
}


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
