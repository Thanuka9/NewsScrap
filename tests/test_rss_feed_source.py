"""Daily News behind Cloudflare (16 Nov 2026): articles come from its paged RSS feed."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from bank_intel.collection import generic_source_engine as engine


def _feed(items):
    body = ''.join(f'<item><title>{t}</title><link>{l}</link><pubDate>{d}</pubDate>'
                   f'<content:encoded><![CDATA[<p>{c}</p>]]></content:encoded></item>' for t, l, d, c in items)
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/">'
            f'<channel>{body}</channel></rss>')


class _Response:
    def __init__(self, text, status=200):
        self.text, self.status_code = text, status


class _Client:
    pages = {}

    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def get(self, url, params=None):
        return _Response(self.pages[(params or {}).get('paged', 1)])


def test_feed_reads_every_page_of_the_window_and_gives_full_articles(monkeypatch):
    import httpx
    words = ' '.join(['word'] * 120)
    _Client.pages = {
        1: _feed([('HNB delivers strong 9M performance', 'https://dailynews.lk/2026/11/15/business/1/hnb', 'Sun, 15 Nov 2026 19:49:00 +0000', words)]),
        2: _feed([('Budget lays groundwork', 'https://dailynews.lk/2026/11/14/local/2/budget', 'Sat, 14 Nov 2026 01:00:00 +0000', words),
                  ('Old story', 'https://dailynews.lk/2026/11/10/local/3/old', 'Tue, 10 Nov 2026 01:00:00 +0000', words)]),
    }
    monkeypatch.setattr(httpx, 'Client', _Client)
    links, diag = engine._discover_rss_feed({'discovery_start_date': '2026-11-14'}, 'https://dailynews.lk/feed/')
    assert diag['pagination_complete'] and not diag['listing_error']
    assert links == ['https://dailynews.lk/2026/11/15/business/1/hnb', 'https://dailynews.lk/2026/11/14/local/2/budget']
    article = engine.article_from_wordpress(links[0], diag['api_records'][links[0]], {'minimum_article_words': 80})
    assert article.valid and article.headline == 'HNB delivers strong 9M performance'
    assert article.fetch_method == 'rss_feed' and article.published_at.startswith('2026-11-16T01:19')


def test_a_blocked_feed_is_an_error_not_an_empty_day(monkeypatch):
    import httpx
    _Client.pages = {1: '<!DOCTYPE html><html><head><title>Just a moment...</title></head></html>'}
    monkeypatch.setattr(httpx, 'Client', _Client)
    links, diag = engine._discover_rss_feed({'discovery_start_date': '2026-11-14'}, 'https://dailynews.lk/feed/')
    assert links == [] and diag['listing_error'] and not diag['pagination_complete']


def test_feed_footer_is_removed():
    html = ('<p>Body text of the story.</p>\n<p>The post <a href="https://dailynews.lk/x">A story</a> '
            'appeared first on <a href="https://dailynews.lk">DailyNews</a>.</p>\n')
    assert engine.FEED_FOOTER.sub('', html) == '<p>Body text of the story.</p>\n'


def test_daily_news_keeps_a_short_complete_feed_item(monkeypatch):
    """CBSL's 74-word warning on AI fake videos of the Governor (4 Dec 2026) is a whole article."""
    import yaml
    config = yaml.safe_load((ROOT / 'config/sources/generic_registry.yaml').read_text(encoding='utf-8'))
    sources = config.get('sources', config)
    minimum = sources['daily_news']['minimum_article_words']
    text = ('The Central Bank of Sri Lanka (CBSL) has warned the public about fake videos and advertisements circulating on '
            'social media, particularly Facebook, featuring AI-generated content impersonating the CBSL Governor. The public '
            'has been urged not to fall victim to these fraudulent advertisements or act on financial advice, investment '
            'opportunities or claims promoted through such content. CBSL has also advised people to verify information '
            'through its official communication channels and refrain from sharing misleading videos.')
    import httpx
    url = 'https://dailynews.lk/2026/12/04/local/1055003/cbsl-warns-public-against-ai-generated-fake-videos-impersonating-governor'
    _Client.pages = {1: _feed([('CBSL warns public against AI-generated fake videos impersonating governor', url,
                                'Fri, 04 Dec 2026 06:48:41 +0000', text)])}
    monkeypatch.setattr(httpx, 'Client', _Client)
    links, diag = engine._discover_rss_feed({'discovery_start_date': '2026-12-04'}, 'https://dailynews.lk/feed/')
    assert links == [url]
    article = engine.article_from_wordpress(url, diag['api_records'][url], sources['daily_news'])
    # 74 words: the old 80-word minimum dropped it as ARTICLE_TOO_SHORT.
    assert len(text.split()) == 74 and minimum <= 74
    assert article.valid


def test_a_feed_page_that_times_out_once_is_read_on_the_retry(monkeypatch):
    # 11 Dec 2026: one read timeout on a single feed page blocked the whole daily run.
    import httpx
    words = ' '.join(['word'] * 120)
    _Client.pages = {
        1: _feed([('HNB delivers strong 9M performance', 'https://dailynews.lk/2026/11/15/business/1/hnb', 'Sun, 15 Nov 2026 19:49:00 +0000', words)]),
        2: _feed([('Old story', 'https://dailynews.lk/2026/11/10/local/3/old', 'Tue, 10 Nov 2026 01:00:00 +0000', words)]),
    }
    calls = []

    class _SlowOnce(_Client):
        def get(self, url, params=None):
            calls.append((params or {}).get('paged', 1))
            if calls.count(2) == 1 and calls[-1] == 2:
                raise httpx.ReadTimeout('The read operation timed out')
            return super().get(url, params)

    monkeypatch.setattr(httpx, 'Client', _SlowOnce)
    monkeypatch.setattr(engine, 'LISTING_RETRY_PAUSE', 0)
    links, diag = engine._discover_rss_feed({'discovery_start_date': '2026-11-14'}, 'https://dailynews.lk/feed/')
    assert diag['pagination_complete'] and not diag['listing_error']
    assert links == ['https://dailynews.lk/2026/11/15/business/1/hnb']
    assert calls == [1, 2, 2]


def test_a_feed_page_that_times_out_twice_is_still_an_error(monkeypatch):
    import httpx

    class _AlwaysSlow(_Client):
        def get(self, url, params=None):
            raise httpx.ReadTimeout('The read operation timed out')

    monkeypatch.setattr(httpx, 'Client', _AlwaysSlow)
    monkeypatch.setattr(engine, 'LISTING_RETRY_PAUSE', 0)
    links, diag = engine._discover_rss_feed({'discovery_start_date': '2026-11-14'}, 'https://dailynews.lk/feed/')
    assert links == [] and diag['listing_error'] and not diag['pagination_complete']
