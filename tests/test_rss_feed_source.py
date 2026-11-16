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
