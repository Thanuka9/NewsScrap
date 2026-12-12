"""Speed changes of 7 Dec 2026 must never change what a run produces."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import sys
import threading
import time

import pytest

from bank_intel.common.file_cache import FileCache
from bank_intel.publication import identity

ROOT = Path(__file__).resolve().parents[1]


# --- file cache --------------------------------------------------------------

def test_cached_read_equals_direct_read_and_is_reused(tmp_path):
    cache = FileCache(tmp_path / 'cache.sqlite3', enabled=True)
    article = tmp_path / 'v001.json'
    article.write_bytes('﻿{"headline": "Rupee – closes",\r\n "body": "x"}'.encode('utf-8'))
    for encoding in ('utf-8', 'utf-8-sig'):
        assert cache.read_text(article, encoding) == article.read_text(encoding=encoding)
    cache.close()
    again = FileCache(tmp_path / 'cache.sqlite3', enabled=True)
    assert again.read_text(article, 'utf-8-sig') == article.read_text(encoding='utf-8-sig')
    assert (again.hits, again.misses) == (1, 0)


def test_changed_file_is_read_again(tmp_path):
    cache = FileCache(tmp_path / 'cache.sqlite3', enabled=True)
    article = tmp_path / 'v001.json'
    article.write_text('{"a": 1}', encoding='utf-8')
    assert cache.read_text(article) == '{"a": 1}'
    cache.flush()
    article.write_text('{"a": 22}', encoding='utf-8')
    assert cache.read_text(article) == '{"a": 22}'
    # Same size, new content and time: still re-read.
    time.sleep(0.01)
    article.write_text('{"a": 33}', encoding='utf-8')
    os.utime(article, ns=(time.time_ns(), time.time_ns()))
    assert cache.read_text(article) == '{"a": 33}'


def test_missing_and_undecodable_files_fail_as_direct_reads_do(tmp_path):
    cache = FileCache(tmp_path / 'cache.sqlite3', enabled=True)
    with pytest.raises(FileNotFoundError):
        cache.read_text(tmp_path / 'absent.json')
    bad = tmp_path / 'bad.json'
    bad.write_bytes(b'\xff\xfe{}')
    with pytest.raises(UnicodeDecodeError):
        cache.read_text(bad, 'utf-8')


def test_unusable_cache_falls_back_to_direct_reads(tmp_path):
    blocker = tmp_path / 'not_a_folder'
    blocker.write_text('x', encoding='utf-8')
    cache = FileCache(blocker / 'cache.sqlite3', enabled=True)
    article = tmp_path / 'a.json'
    article.write_text('{}', encoding='utf-8')
    assert cache.read_text(article) == '{}'
    assert cache.enabled is False


# --- remembered identity features -------------------------------------------

ARTICLES = [
    {'headline': 'HNB Finance records Rs. 1.2 bn profit in 9M', 'body': 'HNB Finance PLC reported a profit of Rs. 1.2 billion '
     'for the nine months, up 12.5% year on year, Dr Anil Perera said.', 'publication_date': '2026-12-04',
     'source_url': 'https://www.ft.lk/business/HNB-Finance-profit/34-801111'},
    {'headline': 'ADB approves $200 m MSME loan to Sri Lanka', 'body': 'The Asian Development Bank approved a '
     'US$ 200 million policy-based loan for micro, small and medium enterprises.', 'publication_date': '2026-12-02',
     'source_url': 'https://www.dailymirror.lk/business-news/ADB-approves/273-123456'},
    {'headline': 'CSE closes higher; ASPI up 0.62%', 'summary': 'The ASPI closed at 21,345.67 on Thursday.',
     'publication_date': '2026-12-04', 'edition_date': '2026-12-05', 'source_url': 'https://economynext.com/cse-closes/'},
    {'headline': None, 'body': None, 'publication_date': ''},
]


@pytest.mark.parametrize('name', ['content_tokens', 'figures'])
def test_text_features_equal_and_are_fresh_copies(name):
    function = getattr(identity, name)
    for article in ARTICLES:
        text = str(article.get('headline') or '') + ' ' + str(article.get('body') or '')
        first = function(text)
        assert first == function.uncached(text)
        first.add('mutated')
        assert function(text) == function.uncached(text)


@pytest.mark.parametrize('name', ['entities', 'event_types', 'headline_names', 'headline_phrases', 'acronyms', 'people',
                                  'event_signature', 'financing_identity'])
def test_article_features_equal_uncached(name):
    function = getattr(identity, name)
    for article in ARTICLES:
        assert function(article) == function.uncached(article) == function(article)


def test_financing_identity_copies_are_independent():
    first = identity.financing_identity(ARTICLES[1])
    first['purposes'].add('mutated')
    assert identity.financing_identity(ARTICLES[1]) == identity.financing_identity.uncached(ARTICLES[1])


def test_same_event_agrees_with_and_without_memo(monkeypatch):
    pairs = [(a, b) for a in ARTICLES[:3] for b in ARTICLES[:3]]
    remembered = [identity.same_event(a, b) for a, b in pairs] + [identity.possible_repeat(a, b) for a, b in pairs]
    monkeypatch.setattr(identity, 'MEMO_ENABLED', False)
    assert remembered == [identity.same_event(a, b) for a, b in pairs] + [identity.possible_repeat(a, b) for a, b in pairs]


# --- parallel collection -----------------------------------------------------

def _collection_module():
    sys.path.insert(0, str(ROOT / 'scripts'))
    spec = importlib.util.spec_from_file_location('run_collection_under_test', ROOT / 'scripts' / 'run_collection.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_sources_run_side_by_side_and_report_in_registry_order(monkeypatch, capsys):
    collection = _collection_module()
    running = []
    peak = [0]
    lock = threading.Lock()

    def fake_source(*, source_key, source_config, run_id):
        with lock:
            running.append(source_key)
            peak[0] = max(peak[0], len(running))
        collection.say(f'{source_key} line 1')
        time.sleep(source_config['seconds'])
        collection.say(f'{source_key} line 2')
        with lock:
            running.remove(source_key)
        return {'source_key': source_key, 'execution_status': 'SUCCESS'}

    monkeypatch.setattr(collection, 'run_source_with_retry', fake_source)
    sources = [('slow', {'name': 'Slow', 'seconds': 0.3}), ('quick', {'name': 'Quick', 'seconds': 0.01}),
               ('middle', {'name': 'Middle', 'seconds': 0.1})]
    results = collection.collect_sources(sources, run_id='r', workers=3)
    assert [r['source_key'] for r in results] == ['slow', 'quick', 'middle']
    assert peak[0] >= 2
    out = capsys.readouterr().out
    # Each source's lines are printed together, not interleaved with another's.
    for key in ('slow', 'quick', 'middle'):
        first, second = out.index(f'{key} line 1'), out.index(f'{key} line 2')
        between = out[first:second]
        assert not any(f'{other} line' in between for other in ('slow', 'quick', 'middle') if other != key)
    assert out.index('quick line 2') < out.index('slow line 1')


def test_one_worker_keeps_the_old_sequential_run(monkeypatch):
    collection = _collection_module()
    order = []
    monkeypatch.setattr(collection, 'run_source_with_retry',
                        lambda *, source_key, source_config, run_id: order.append(source_key) or {'source_key': source_key})
    results = collection.collect_sources([('a', {}), ('b', {})], run_id='r', workers=1)
    assert order == ['a', 'b'] and [r['source_key'] for r in results] == ['a', 'b']


def test_a_source_that_raises_still_stops_the_run(monkeypatch):
    collection = _collection_module()

    def broken(*, source_key, source_config, run_id):
        raise RuntimeError('collector crashed')

    monkeypatch.setattr(collection, 'run_source_with_retry', broken)
    with pytest.raises(RuntimeError, match='collector crashed'):
        collection.collect_sources([('a', {}), ('b', {})], run_id='r', workers=2)


# --- model result cache (9 Dec 2026) -------------------------------------------

def _finbert_with_counter(monkeypatch):
    import numpy as np
    from bank_intel.intelligence.finbert_engine import FinBertAnalysis, FinBertEngine
    engine = FinBertEngine()
    calls = []

    def compute(*, headline, article_text):
        calls.append(headline)
        analysis = FinBertAnalysis(model_name=engine.model_name, sentiment_label='neutral', sentiment_confidence=0.8,
                                   sentiment_probabilities={'negative': 0.1, 'neutral': 0.8, 'positive': 0.1},
                                   headline_chunks=1, body_chunks=2, embedding_dimension=3, device='cpu')
        return analysis, np.array([0.1, 0.2, len(article_text)], dtype=np.float32)

    monkeypatch.setattr(engine, '_analyse_uncached', compute)
    return engine, calls


def test_finbert_results_are_reused_exactly_and_keyed_by_text(monkeypatch):
    import numpy as np
    engine, calls = _finbert_with_counter(monkeypatch)
    first = engine.analyse(headline='CBSL holds rates', article_text='Body one')
    again = engine.analyse(headline='CBSL holds rates', article_text='Body one')
    assert calls == ['CBSL holds rates']
    assert again[0] == first[0] and np.array_equal(again[1], first[1]) and again[1].dtype == np.float32
    engine.analyse(headline='CBSL holds rates', article_text='Body two, edited')
    assert len(calls) == 2


def test_finbert_cache_is_per_model_and_can_be_switched_off(monkeypatch):
    engine, calls = _finbert_with_counter(monkeypatch)
    engine.analyse(headline='H', article_text='B')
    engine._fingerprint = engine._cache_fingerprint() + ['another snapshot']
    engine.analyse(headline='H', article_text='B')
    monkeypatch.setenv('NEWS_INFERENCE_CACHE', '0')
    engine.analyse(headline='H', article_text='B')
    assert len(calls) == 3


def test_stage_a_results_are_reused_and_failures_are_not_cached(monkeypatch):
    from bank_intel.intelligence.finbert_engine import load_ml_config
    from bank_intel.intelligence.relevance_engine import SupervisoryRelevanceAnalysis, SupervisoryRelevanceEngine
    config = load_ml_config()
    config = {**config, 'supervisory_relevance': dict(config['supervisory_relevance']['stage_a'])}
    engine = SupervisoryRelevanceEngine(config=config)
    calls, status = [], ['ERROR']

    def compute(*, headline, article_text):
        calls.append(headline)
        return SupervisoryRelevanceAnalysis(
            enabled=True, status=status[0], model_id='m', model_path='p', predicted_label='KEEP', confidence=0.9,
            probabilities={'NOISE': 0.1, 'KEEP': 0.9}, headline_chunks=1, body_chunks=1, max_body_chunks=5,
            device='cpu', provenance_status='x', production_role='y')

    monkeypatch.setattr(engine, '_analyse_uncached', compute)
    engine.analyse(headline='H', article_text='B')
    status[0] = 'SUCCESS'
    first = engine.analyse(headline='H', article_text='B')
    assert engine.analyse(headline='H', article_text='B') == first
    assert len(calls) == 2


def test_new_model_files_give_new_cache_keys(tmp_path):
    from bank_intel.intelligence import inference_cache
    (tmp_path / 'config.json').write_text('{}')
    (tmp_path / 'model.safetensors').write_bytes(b'v1')
    before = inference_cache.file_fingerprint(tmp_path)
    (tmp_path / 'model.safetensors').write_bytes(b'v2 retrained')
    assert inference_cache.file_fingerprint(tmp_path) != before


# --- flow audit reads only the window (9 Dec 2026) -----------------------------

def test_flow_audit_skips_only_date_folders_before_the_window(tmp_path):
    from datetime import date
    sys.path.insert(0, str(ROOT / 'scripts'))
    import audit_news_flow
    for day in ('2026-01-05', '2026-12-06', '2026-12-07', '2026-12-09', 'undated'):
        (tmp_path / day / 'article').mkdir(parents=True)
    kept = {p.parent.name for p in audit_news_flow.staged_article_folders(tmp_path, date(2026, 12, 8))}
    # One day of margin before the window start; folders not named by date are always read.
    assert kept == {'2026-12-07', '2026-12-09', 'undated'}
