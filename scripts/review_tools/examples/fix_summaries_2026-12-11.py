"""Record source-checked wording in the signed decisions before release QA (11 Dec 2026).

Every summary has at least 80 words (editor, 9 Dec 2026). These replace extracted text that was only
an attendance list (HNB-MDF), opened with a photo caption (BOC, People's Bank), ended on an opening
quote (scam operators, ComBank), named an unidentified index (CAL), mislabelled a valuation (JXG),
copied a typo ('34.87 points or 20,871.02', CSE), repeated a figure (President), or fell short of 80 words (BOC, Lankaputhra, NDB Wealth Money Fund, CBSL business survey).
"""
import csv
from pathlib import Path

DECISIONS = Path('data/processed/reports/2026-12-11/window_1d/news_material_editorial_decisions.csv')
MIN_WORDS = 80
SUMMARIES = {
    'Online scam operations':
        'Sri Lanka has not prosecuted a single international scam operator for transnational crime, Committee on Public Finance Chair Harsha de Silva told Parliament on 10 December, because the Gambling Regulatory Authority, legally established on 1 December 2025, still has no regulations of its own. He said 1,093 people were arrested from January to September, but they were only sent out for visa violations or overstays. The Authority’s latest target is to publish regulations covering casinos and online gambling by 31 December. De Silva said operators who had worked in scam compounds in the Philippines, Laos and Vietnam were now running scams from offices in Colombo 7, after the Philippines banned offshore gaming operators in October 2025.',
    'Bank of the Year – Sri Lanka 2026':
        'Bank of Ceylon has been named ‘Bank of the Year – Sri Lanka 2026’ by The Banker, the Financial Times Group publication whose awards cover more than 130 countries; BOC also won the title in 2021, 2023 and 2024. In 2025 the state bank recorded a profit after tax of Rs 76 billion and contributed about Rs 76.7 billion to government revenue through taxes. Its total assets exceeded Rs 5.5 trillion, deposits reached Rs 4.4 trillion and gross loans and advances Rs 2.7 trillion. BOC holds Fitch’s AA+(lka) rating, the highest in the banking industry, and completed an oversubscribed Rs 30 billion Basel III-compliant Tier II debenture issue, the largest in Sri Lanka’s history.',
    'ComBank pledges catalytic role':
        'Commercial Bank of Ceylon has pledged to play a catalytic role in financing Sri Lanka’s transition to sustainable and responsible business. Speaking as chief guest at the Sri Lanka Sustainability Summit 2026 at the Cinnamon Grand, Colombo, on 7 December, Managing Director and CEO Sanath Manatunge said the country’s largest private sector bank would “not merely finance Sri Lanka’s growth” but “finance Sri Lanka’s transition”. Commercial Bank was principal partner of the one-day summit, convened by the Sri Lanka Brand Forum under the theme ‘Reimagining Sri Lanka’s Responsible Future’, which brought together speakers from business, government, finance, academia and civil society to discuss turning sustainability commitments into practical, measurable action.',
    'HNB and MDF':
        'Hatton National Bank has partnered with the Australian Government’s Market Development Facility (MDF) to expand access to finance in four agricultural export sectors: coconut, specialty coffee, tea and TomEJC mango. Under an MoU signed on 6 November at HNB Towers, Colombo, the two will explore financing for modern irrigation, cultivation expansion, quality improvement, post-harvest processing and productivity-enhancing technology across the value chain, from farmers to processors and exporters. HNB Managing Director and CEO Damith Pallewatte said directing finance to high-potential sectors would help generate foreign exchange and opportunities in rural communities, and Australian High Commissioner Matthew Duckworth said access to finance was critical for Sri Lankan farmers and agricultural businesses.',
    'Lankaputhra Bank loan irregularities':
        'The Committee on Public Enterprises (COPE) found that the Regional Development Bank (RDB) had to make Rs 784 million of additional provisions for non-performing loans it took over from Lankaputhra Development Bank in their merger. About 39% of Lankaputhra’s loan portfolio, nearly Rs 2.5 billion, was non-performing at the takeover; RDB recovered about Rs 1.4 billion over the following seven years, leaving nearly Rs 1.1 billion outstanding. Amounts due from just 13 major borrowers total Rs 517.47 million of loan capital and Rs 1.078 billion of unpaid interest. Examining the Auditor General’s reports for 2016 and 2017, COPE cited weak checks on repayment capacity, incomplete loan files, missing mortgage documents and possible political influence in approvals.',
    'People’s Bank clinches':
        'People’s Bank has won four awards at the Gazet International Awards 2026: Best Digital Bank, Best SME Bank and Best Retail Bank in Sri Lanka for 2026, and Excellence in Financial Inclusion. The state bank, established in 1961, has consolidated assets of more than Rs 3.9 trillion and over 15.2 million customers, served through 746 branches and service centres and more than 300 self-banking units. It has more than 4 million digital customers, and over 80% of its customer transactions now go through digital channels. Gazet International’s annual awards cover banking, finance, insurance, technology and telecommunications.',
    'NDB Wealth Money Fund':
        'Fitch Ratings has assigned the NDB Wealth Money Fund a first-time National Fund Credit Quality Rating of AA+f(lka) and a National Fund Market Risk Sensitivity Rating of S2(lka). Managed by NDB Wealth Management, it is Sri Lanka’s largest money market fund, with about Rs 51 billion of assets under management at end-October 2026. The credit rating reflects very high portfolio credit quality relative to other Sri Lankan funds, invested in government securities, repurchase agreements backed by them and deposits with financial institutions; S2 indicates low sensitivity to interest rate and credit spread movements. The fund was launched in 2012 as the Eagle Money Fund, and Hatton National Bank holds its assets as trustee.',
    'Business sentiment slips in 3Q':
        'The Central Bank’s Business Outlook Survey shows its Business Condition Index edged down to the neutral level of 100 in the third quarter of 2026 from 101 in the second, as uncertainty from the Middle East conflict weighed on sentiment, mainly in agriculture and industry; it is projected to rise to 104 in the fourth quarter. The demand index was 122, projected at 135, and sales volume 131, projected at 149. Firms reported higher input and output prices and expect both to rise in 4Q. Demand for bank credit stood at 124, mainly for operational purposes, and is projected at 128. The survey of about 100 firms was taken before the recent monetary policy decision.',
    'Fed hike could add pressure on rupee':
        'A stronger US dollar and higher US interest rates could keep pressure on emerging-market currencies, including the rupee, and raise external borrowing costs, CAL Research said after the US Federal Reserve raised its policy rate by 25 basis points to 4.00-4.25% on Wednesday, its second hike of 2026. The Fed’s projections put the median 2027 policy rate around 4.6%, implying about two more hikes next year, and do not see inflation back at its 2% target until 2029. The US Dollar Index has risen 2.3% since early November to about 104.7 and is up 6.5% this year. Sri Lanka plans to raise $1.5 billion from international capital markets next year.',
    'CSE ends down 0.17% on mixed sentiment':
        'The Colombo stock market fell for a fifth straight session on Thursday 10 December as mixed sentiment prevailed. The ASPI ended down 0.17%, or 34.87 points, at 20,871.02, and the S&P SL20 slipped 0.07%, or 4.23 points, to 6,006.96. Turnover was over Rs 3.7 billion on more than 124.6 million shares, lifted by Janashakthi’s purchase of a 25.44% stake in Amana Takaful: the insurance sector accounted for 61% of the day’s turnover, and banking and capital goods for 24% together. Foreign investors were net sellers, with a net outflow of Rs 145.7 million.',
    'President vows no reversal of anti-graft drive':
        'President Anura Kumara Dissanayake pledged that the Government’s anti-corruption drive would be strengthened and would not be reversed under any circumstances, speaking at the national commemoration of International Anti-Corruption Day at the University of Colombo. He cited losses of more than Rs 500 billion of taxpayers’ money at SriLankan Airlines since it was taken over in 2008, and of Rs 70 billion at Mattala Airport, as evidence of the long-term economic cost of corruption, and asked what feasibility studies had informed those decisions.',
    'Amana Takaful':
        'Janashakthi PLC (JXG) bought 25.44% of Amana Takaful PLC for about Rs 2.2 billion on 10 December, raising its holding in the insurer to 28%. It purchased 76,186,745 voting shares at Rs 29 each; with the 7,676,295 shares (2.56%) it already held, it now owns 83,863,040 shares. The price values Amana Takaful at about Rs 8.7 billion, and the insurer becomes an associate of the JXG group. The purchase is funded from internally generated funds, with First Capital Advisory Services as manager and financial adviser. Amana Takaful, a pioneer of Takaful insurance in Sri Lanka with general and life businesses, also has exposure to the Maldives and Central Asia.',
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
