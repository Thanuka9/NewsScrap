"""Record source-checked wording in the signed decisions before release QA (9 Dec 2026)."""
import csv
from pathlib import Path

DECISIONS = Path('data/processed/reports/2026-12-09/window_1d/news_material_editorial_decisions.csv')
SUMMARIES = {
    'CBSL responds: IMF reveals NDB':
        'The Central Bank of Sri Lanka said the Daily FT’s 8 December report misinterpreted the IMF’s 2026 Article IV staff report on the internal fraud at National Development Bank PLC as inconsistent with CBSL’s earlier statements, and asked for corrections. CBSL said the deposit withdrawals after the fraud was disclosed in April were a market reaction, distinct from any direct effect of the fraudulent transactions on customer accounts. It reiterated that no customer accounts or deposits were directly affected and that NDB’s capital adequacy ratios, despite their decline, remain above the regulatory minimums.',
    'Sampath Bank seeks shareholder approval for bond issue':
        'Sampath Bank PLC has called an extraordinary general meeting on 7 January 2027 to seek shareholder approval for a Basel III-compliant Tier 2 issue of listed, rated, unsecured, subordinated, redeemable debentures, which may be green or sustainability bonds, with a non-viability conversion feature. The bank first announced the capital-raising plan on 1 October.',
    'Most Respected Life Insurer':
        'AIA Insurance Lanka was named Sri Lanka’s Most Respected Life Insurance Company in the 2026 Most Respected Entities rankings by PepperCube Consultants and LMD, a survey based on perceptions of leadership, performance and reputation.',
    'Alpha Fire Services acquires Maxaire':
        'Alpha Fire Services PLC, a fire protection and detection company, acquired 99.55% of electrical contracting firm Maxaire Ltd. for Rs. 129.4 million, buying 199,100 shares from its existing shareholders on 7 December. The company said the deal broadens its engineering capabilities and creates a platform for growth in Sri Lanka and the Maldives.',
    'Cabinet nod for new forex regulations':
        'The Cabinet approved new regulations under Section 22 of the Foreign Exchange Act to replace the controls on certain outward capital transactions by residents that expire on 19 December. The Central Bank recommended the new order to increase the existing limits on specific capital transactions by residents; Cabinet Spokesman Dr. Nalinda Jayatissa said the limits were not set out in the Cabinet paper. Relaxations planned for June 2026 under the IMF programme were not implemented because of economic and geopolitical pressures in the first half of the year.',
    'Debt Office rejects T-bill bids':
        'The Public Debt Management Office rejected bids at the 25 November Treasury bill auction after primary dealers sought much higher yields following the Central Bank’s 25-basis-point policy rate increase, Deputy Finance Minister Dr. Anil Jayantha Fernando told Parliament. The Government then accepted a 10.9% yield on 2 December, raising Rs. 37 billion through a tap facility, and dealers later supplied about Rs. 40 billion, or 40% of the required borrowing. He said an adequate cash buffer allowed the Government to avoid borrowing at any cost.',
    'stocks close down 0.41-pct':
        'The Colombo Stock Exchange closed lower on Tuesday: the All Share Price Index fell 0.41% or 85.93 points to 20,941.18, and the S&P SL20 fell 0.08% or 4.94 points to 6,021.48. Turnover was Rs. 5.66 billion, boosted by a large negotiated crossing in Seylan Bank; banks accounted for Rs. 5.23 billion.',
    'Only Rs. 87.6 b of Rs. 500 b Ditwah recovery':
        'Only about Rs. 87.6 billion of the Rs. 500 billion set aside for recovery from Cyclone Ditwah was spent this year, officials told Parliament’s Committee on Public Finance, citing procurement delays and shortages of raw materials for road reconstruction. On 3 December the Committee approved a supplementary estimate of Rs. 260 billion for 2027, the unutilised balance, to continue restoring damaged infrastructure. The allocation exceeds the Public Financial Management Act’s 13% ceiling on primary expenditure for a second year, which the Act permits with Parliament’s approval in an emergency.',
    'Private investment to slide to 18.5% of GDP in 2027':
        'The IMF’s latest staff report cut its forecast for private investment in 2027 to 18.5% of GDP, from 19.6% at the May review and 24.1% in 2025, and expects it to stay below 19% through 2031. National savings are projected to fall from 31.2% of GDP in 2025 to 24.0% in 2027, while public investment rises to 5.8% of GDP with post-cyclone reconstruction. The IMF raised its growth forecasts to 4.3% for 2026 and 3.9% for 2027, from 3.0% and 3.2%.',
    'rises nine spots to 119th in 2026 Economic Freedom Report':
        'Sri Lanka rose nine places to 119th of 165 countries in the Fraser Institute’s Economic Freedom of the World: 2026 Annual Report, based on 2024 data, with its score up to 5.98 out of 10 from 5.81. It ranked 42nd for government spending and 83rd for property protection, but 151st for sound money, 123rd for openness to trade and 104th for regulation.',
    'SriLankan Airlines may need outside experts':
        'The IMF’s latest staff report said SriLankan Airlines should press ahead with its turnaround strategy to restore financial viability and, if necessary, recalibrate it with help from external experts. The airline has had no permanent CEO since April 2025, and its board has shrunk to three government officials. The IMF said the nine largest state-owned enterprises average a return on equity of just 3%, and called for Statements of Corporate Intent with operational and financial targets and timely audited accounts.',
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
