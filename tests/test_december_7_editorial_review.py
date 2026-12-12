import csv
import json

import pytest

from bank_intel.publication.backlog import add_recovered_evidence
from bank_intel.publication.evidence import clean_lead
from bank_intel.publication.identity import entities, possible_repeat, same_event
from bank_intel.publication.workflow import _event_text, load_data, prepare


def test_generic_legislation_words_do_not_join_unrelated_bills():
    cricket = {
        'headline': 'Sri Lanka Cricket Bill passed in Parliament',
        'body': 'Parliament passed the Sri Lanka Cricket Bill as part of cricket governance reforms.',
        'source_url': 'https://adaderana.lk/news/252900', 'publication_date': '2026-12-07',
    }
    foreign_fighters = {
        'headline': 'Speaker endorses the Prevention of Foreign Terrorist Fighters Bill',
        'summary': 'The Speaker endorsed the Prevention of Foreign Terrorist Fighters Bill in Parliament.',
        'source_url': 'https://island.lk/speaker-endorses-foreign-terrorist-fighters-bill/',
        'publication_date': '2026-12-04',
    }
    assert 'name:bill' not in entities(cricket)
    assert not same_event(cricket, foreign_fighters)
    assert not possible_repeat(cricket, foreign_fighters)


def test_same_dealer_does_not_join_different_lenders_deals():
    sdb = {
        'headline': 'SDB bank partners Ideal Motors expand access for Mahindra vehicle financing',
        'body': 'SDB bank has partnered with Ideal Motors Private Limited to expand access to Mahindra vehicle ownership through tailored leasing.',
        'source_url': 'https://dailynews.lk/business/sdb-ideal-motors',
        'publication_date': '2026-12-07',
    }
    siyapatha = {
        'headline': 'Siyapatha Finance signs MoU with Ideal Motors to enhance vehicle leasing',
        'summary': 'Siyapatha Finance PLC and Ideal Motors signed an agreement to expand financing options for Mahindra vehicles.',
        'source_url': 'https://ft.lk/financial-services/siyapatha-ideal-motors',
        'publication_date': '2026-12-03',
    }
    same_deal = dict(sdb, headline='Ideal Motors partners with SDB for Mahindra leasing',
                     source_url='https://ft.lk/financial-services/ideal-motors-sdb')
    assert not same_event(sdb, siyapatha)
    assert not possible_repeat(sdb, siyapatha)
    assert same_event(sdb, same_deal)


def test_two_author_byline_with_publisher_typo_is_removed():
    lead = 'Despite the recent surge in inflation, the minister expects price pressures to ease.'
    assert clean_lead('By Ajith Siriwardana dn Yohan Perera ' + lead) == lead


def test_recovered_article_and_signed_summary_go_through_normal_compiler(tmp_path):
    folder = tmp_path / 'inputs'
    folder.mkdir()
    audit, inventory, evidence = (folder / name for name in ('audit.json', 'inventory.csv', 'recovered.json'))
    source_url = 'https://dailynews.lk/2026/12/04/local/1055003/cbsl-fake-videos-warning'
    article = {
        'headline': 'CBSL warns the public about videos impersonating its governor',
        'source_url': source_url, 'source_name': 'Daily News',
        'publication_date': '2026-12-04', 'published_at': '2026-12-04T12:18:41+05:30',
        'body': 'The Central Bank of Sri Lanka warned the public about fake videos impersonating its governor. It asked consumers to verify investment offers on official channels before acting.',
    }
    audit.write_text(json.dumps({'audit': []}), encoding='utf-8')
    inventory.write_text('source_url,source_name,headline,publication_date\n', encoding='utf-8')
    evidence.write_text(json.dumps([article]), encoding='utf-8')
    completed = '2026-12-07T09:14:24+05:30'
    status = folder / 'daily_news.json'
    status.write_text(json.dumps({'completed_at': completed, 'extraction_failures': []}), encoding='utf-8')
    output = tmp_path / 'output'
    with pytest.raises(ValueError, match='absent from collector failures'):
        add_recovered_evidence(audit, inventory, evidence, folder, output)
    status.write_text(json.dumps({'completed_at': completed, 'extraction_failures': [{'url': source_url}]}),
                      encoding='utf-8')
    recovered_audit, recovered_inventory = add_recovered_evidence(audit, inventory, evidence, folder, output)
    assert load_data(recovered_audit, recovered_inventory) == [dict(article, first_seen_at=completed)]

    decisions = folder / 'decisions.csv'
    reviewed = 'The Central Bank warned about fake videos impersonating its governor.'
    decision = {
        'source_url': source_url, 'review_decision': 'INCLUDE', 'reviewer': 'Test editor',
        'review_notes': 'Recovered article text reviewed.', 'editorial_section': 'KEY_BANKING_SUPERVISORY',
        'editorial_summary': reviewed,
    }
    with decisions.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(decision))
        writer.writeheader()
        writer.writerow(decision)
    work, events, counts, _ = prepare(date_iso='2026-12-07', audit=recovered_audit,
                                     inventory=recovered_inventory, sent_paths=[], review_decisions=decisions)
    assert work[0]['assessment']['late_news_status'] == 'LATE_DISCOVERY'
    assert counts['included'] == 1
    assert _event_text(events[0])[1] == reviewed



def test_policy_rate_advice_is_distinct_from_price_index_release():
    advice = {'headline': 'Backs rate rise; urges CBSL to stay ready to tighten',
              'publication_date': '2026-12-07',
              'body': 'The IMF backed the Central Bank of Sri Lanka decision to raise its policy rate. Headline inflation reached 9.4 percent in November.'}
    price_index = {'headline': 'CCPI inflation jumps to 9.4% in Nov.',
                   'publication_date': '2026-12-01',
                   'summary': 'Colombo Consumer Price Index inflation accelerated to 9.4 percent in November, the Central Bank reported.'}
    commentary = {
        'headline': 'Recent inflation above 8-pct driven by supply shocks: ex-CB governor',
        'publication_date': '2026-12-04',
        'summary': 'The former Central Bank governor said recent inflation reflected global energy supply shocks and local food pressures.',
    }
    assert not same_event(advice, price_index)
    assert not same_event(advice, commentary)


def test_weekly_liquidity_is_new_even_when_the_previous_figure_is_repeated():
    from bank_intel.publication.reconcile import new_development

    old = {'headline': 'Money market liquidity hits new all-time high',
           'summary': 'Money market liquidity as at the week ending 27 November hit Rs. 472.44 billion.'}
    update = {'headline': 'Money market liquidity extends record-breaking run',
              'body': 'The money market liquidity surplus as at the week ending 4 December hit Rs. 487.62 billion, compared with Rs. 472.44 billion.'}
    repeat = dict(update, body='The money market liquidity surplus for the week ended 27 Nov hit Rs. 472.44 billion.')
    assert new_development(update, old)
    assert not new_development(repeat, old)
