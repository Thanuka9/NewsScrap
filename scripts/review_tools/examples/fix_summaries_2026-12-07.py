"""Record source-checked wording in the signed decisions before release QA."""
import csv
from pathlib import Path

DECISIONS = Path('data/processed/reports/2026-12-07/window_1d/news_material_editorial_decisions.csv')
SUMMARIES = {
    'defrauded from Matara Co-operative':
        'Public Security Minister Ananda Wijepala told Parliament that investigators were examining an alleged fraud of about Rs. 5 billion at the Matara co-operative. Former MP Buddhika Pathirana was arrested and remanded in connection with the money-laundering investigation.',
    'IMF backs CBSL rate hike':
        'The IMF backed the Central Bank of Sri Lanka’s 25-basis-point rate increase in November. It advised CBSL to retain a tightening bias until inflation pressures ease and to be ready to raise rates again if the pressure broadens or inflation expectations move further from target.',
    'Merchant Bank of Sri Lanka & Finance to raise':
        'Merchant Bank of Sri Lanka & Finance plans a five-year listed debenture issue of up to Rs. 1 billion. It will initially offer five million subordinated, unsecured, redeemable debentures at Rs. 100 each and may offer a further five million if the issue is oversubscribed. Subscriptions are scheduled to open on 14 December.',
    'Five reform benchmarks missed':
        'IMF Mission Chief Evan Papageorgiou said Sri Lanka had met 12 of the 17 structural benchmarks assessed in the seventh review, some after their deadlines. The five outstanding benchmarks include measures on electricity tariffs, Aswesuma recertification and the medium-term revenue strategy.',
    'Restructuring: CEB unbundled':
        'Sri Lanka has split the Ceylon Electricity Board into six entities, four of which fall under the Public Utilities Commission of Sri Lanka. Commission chair Lalitha Chandralal told the Committee on Public Finance that the system operator, the regulator and the ministry still need to establish market structures and competitive concession models. She estimated that a fully functioning market could take three to four years.',
    'CSE ends week negatively':
        'The Colombo Stock Exchange ended the week of 4 December with the ASPI down 91.8 points (0.4%) and the S&P SL20 down 5.1 points (0.1%). Friday’s session was mixed, with the ASPI down 38 points and the S&P SL20 up about one point. Friday turnover was about Rs. 1.2 billion, against a daily average of Rs. 1.3 billion for the week.',
    'Aswesuma to digital ID':
        'The IMF’s Selected Issues paper reviewed delays in Sri Lanka’s social safety net and digital public infrastructure reforms. Household enumeration rose from about 60% at end-July to 93% at end-September, although approval delays remained. By October 2026, GovPay had processed more than Rs. 6 billion in payments across 306 government entities.',
    'Glomark partners with Mintpay':
        'Glomark has introduced Mintpay across its supermarket network. Customers can choose to pay immediately or use buy-now-pay-later and can earn Mint Coins on eligible purchases. One Mint Coin is earned for every Rs. 100 spent through Mintpay and is worth Rs. 1.',
    'Inflation to ease by second half':
        'Deputy Finance Minister Anil Jayantha Fernando told Parliament that inflation may remain elevated over the next few months before easing towards the Central Bank’s 5% target in the second half of 2027.',
    'First Capital-Bunty Loves Chocolates':
        'The children’s book Bunty Loves Chocolates was launched at the Colombo Swimming Club. The book uses everyday experiences to introduce children to financial literacy. First Capital supported the launch as the financial literacy partner.',
    'Seylan Bank opens 300th':
        'Seylan Bank opened its 300th Pahasara library at Co/Dharmaraja Maha Vidyalaya in Piliyandala. The school marked the opening with a series of activities, including financial literacy sessions for students.',
    'Modest selling seen across':
        'Secondary government bond trading was thin on Friday, 4 December. Selected 2030 maturities traded at yields of 11.15% to 11.35%. The 15 October 2034 bond traded at 12.24%, while the 15 August 2036 bond traded between 12.25% and 12.38%.',
    '2.2-pct inflation spike':
        'Deputy Finance Minister Anil Jayantha Fernando told Parliament that the West Asia energy shock contributed 2.2 percentage points to Sri Lanka’s 9.4% inflation rate in November.',
    'CoPF approves supplementary estimate':
        'The Committee on Public Finance approved a Rs. 31.8 billion supplementary estimate from the Ministry of Transport, Highways and Urban Development for government development projects.',
    'Standard Chartered digital banking services':
        'Standard Chartered’s digital banking services were disrupted in several Asian and African markets over the weekend. A regulator said the bank had suspended some services after introducing new cybersecurity measures. Downdetector data indicated that the disruption in Singapore lasted more than 24 hours.',
    'No IMF conditions on relief':
        'Deputy Finance Minister Anil Jayantha Fernando said the IMF had advised Sri Lanka to target fuel and electricity relief to specific groups. He told Parliament that funds had been allocated for fuel relief and that the Government was considering a possible cut in fuel prices in January.',
    'When prevention fails':
        'Speakers at the Daily FT–CICRA Cyber Security Summit, including Bank of Ceylon CISO Iresh Ratnayake, discussed how firms can keep critical services running during cyber incidents. The panel considered incident response, recovery and the risks of depending on interconnected systems and third-party providers.',
    'Money market liquidity extends':
        'Sri Lanka’s money-market liquidity surplus reached Rs. 487.62 billion in the week ended 4 December, up from Rs. 472.44 billion at the previous week’s close.',
    'Vallibel Finance powers ahead':
        'Vallibel Finance reported gross income of Rs. 18 billion for the six months ended 30 September 2026, up 54.8% year on year. Profit before tax rose 29.4% to Rs. 3.6 billion, and profit after tax rose 29.5% to Rs. 2.2 billion. Total assets reached Rs. 209.1 billion.',
    'JXG secures double-notch upgrade to BBB+ investment grade rating from Lanka':
        'Lanka Rating Agency raised Janashakthi PLC’s credit rating two notches, from BBB- to BBB+, with a stable outlook. The agency cited improvements in capitalisation, liquidity and financial position following the company’s Rs. 5 billion initial public offering in April 2026.',
    'Women-led businesses explore capital market':
        'The Colombo Stock Exchange held a forum for women entrepreneurs on ways to raise capital through the market. The National Chamber of Commerce of Sri Lanka and the Women’s Chamber of Industry and Commerce co-organised the event.',
    'Govt. says vehicle import surcharge removal':
        'Deputy Finance Minister Anil Jayantha Fernando said the Government would decide whether to remove or revise the additional vehicle import surcharge after assessing economic conditions. In its letter of intent to the IMF, the Government had pledged to remove the surcharge by the end of December. The levy raised the effective customs duty on selected imports from 30% to 45%.',
    'Private borrowing nearly halves':
        'Outstanding bank credit to Sri Lanka’s private sector reached Rs. 11.9 trillion in October, up Rs. 128.1 billion from September. The monthly increase was 48% smaller than in October 2025. Annual growth slowed for a fifth consecutive month, to 21.8% from 23.6% in September, according to provisional CBSL data.',
    'SL needs zero-cost reforms':
        'Economist Shantayanan Devarajan called for regulatory reforms that cost the Budget nothing and a follow-up IMF programme to sustain stabilisation. Speaking at a 2027 Budget webinar, he said stronger productivity was needed to approach 7% growth given stagnant labour supply and weak investment.',
    'Bolder reforms could push growth':
        'IMF staff estimated that a more ambitious reform package could add about 1.4 percentage points a year to Sri Lanka’s growth, compared with about 0.4 percentage points at the current reform pace. In the IMF’s Selected Issues paper, sustained reform could lift medium-term growth from about 3.5% to 5% or higher.',
    'cut taxes, amend Central Bank Act':
        'Opposition MP and former finance minister Ravi Karunanayake called for lower indirect taxes and changes to the Central Bank Act. He argued in Parliament that current tax rates weigh on businesses and called for policies to support private investment, production and growth.',
    'cash buffer to block primary dealer rate hikes':
        'Deputy Finance Minister Anil Jayantha said the Public Debt Management Office used its cash buffer to reject Treasury bill bids in late November. He told Parliament that the office wanted to avoid accepting excessive yields after the Central Bank increased its policy rate.',
    'CBSL warns public against AI-generated fake videos':
        'The Central Bank of Sri Lanka warned about AI-generated videos and advertisements impersonating its governor on social media. It asked the public to verify information through official CBSL channels and avoid acting on financial advice, investment offers or other claims promoted in the videos.',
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
