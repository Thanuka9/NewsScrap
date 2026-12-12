"""Keep tests out of the operational data folders."""
import pytest


@pytest.fixture(autouse=True)
def isolated_source_status(tmp_path, monkeypatch):
    # Collector tests call the real writer; send its files to a temporary root.
    from bank_intel.common import source_status
    status_root = tmp_path / 'source_status'
    monkeypatch.setattr(source_status, 'STATUS_ROOT', status_root)
    monkeypatch.setattr(source_status, 'HISTORY_ROOT', status_root / 'history')


@pytest.fixture(autouse=True)
def rule_based_grouping(monkeypatch, request):
    # Loading FinBERT in every grouping test would be slow; the semantic pass
    # has its own test that uses the real model.
    if 'semantic_model' not in request.keywords:
        from bank_intel.publication import reconcile
        monkeypatch.setattr(reconcile, 'SEMANTIC_MATCHING', False)


@pytest.fixture(autouse=True)
def second_look_only_when_marked(monkeypatch, request):
    # Fixture editions were signed without the second-look model, so it is off for the whole
    # session (module-scoped fixtures build before this runs); its own tests switch it on.
    if 'second_look' in request.keywords:
        monkeypatch.setenv('NEWS_SECOND_LOOK', '1')


@pytest.fixture(autouse=True)
def no_live_writing(monkeypatch):
    # A key on the developer's machine must never make a test call the paid API.
    monkeypatch.setenv('NEWS_WRITING', '0')


@pytest.fixture(autouse=True)
def fresh_identity_memo():
    # Remembered features must not carry one test's patched word lists into the next.
    from bank_intel.publication import identity
    identity.clear_memo()


def pytest_configure(config):
    import os
    import tempfile
    os.environ['NEWS_SECOND_LOOK'] = '0'
    # Tests read through the file cache too, but never write the operational one.
    os.environ['NEWS_FILE_CACHE_DB'] = os.path.join(tempfile.mkdtemp(prefix='news_file_cache_'), 'file_cache.sqlite3')
    config.addinivalue_line('markers', 'semantic_model: loads the real FinBERT model for the semantic grouping pass')
    config.addinivalue_line('markers', 'second_look: uses the trained second-look word model')


@pytest.fixture(autouse=True)
def isolated_inference_cache(tmp_path, monkeypatch):
    # Model results are cached on disk (9 Dec 2026); tests must not read or fill the live cache.
    from bank_intel.intelligence import inference_cache
    monkeypatch.setattr(inference_cache, 'CACHE_PATH', tmp_path / 'inference_cache.sqlite')
