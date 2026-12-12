"""On-disk cache of model results per article text (9 Dec 2026).

Every run re-scored every article in its window: 401 articles, about 11 minutes, on
9 Dec 2026 when 87 were new. A result depends only on the model, its settings and the text,
so it is stored under a key made from all three and reused by later runs, resumes and the
release stage's semantic pass, which then need not load FinBERT at all.

One SQLite file rather than a file per article: on this machine every file open costs about
30 ms. NEWS_INFERENCE_CACHE=0 turns the cache off.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
import sqlite3

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CACHE_PATH = PROJECT_ROOT / 'data' / 'cache' / 'inference_cache.sqlite'


def enabled() -> bool:
    return os.environ.get('NEWS_INFERENCE_CACHE', '1') != '0'


def file_fingerprint(folder: Path, names=('config.json', 'model.safetensors', 'pytorch_model.bin')) -> list:
    """Size and modification time of the model files: a retrained model gets new keys."""
    out = []
    for name in names:
        path = Path(folder) / name
        if path.is_file():
            stat = path.stat()
            out.append([name, stat.st_size, stat.st_mtime_ns])
    return out


def text_key(namespace: str, fingerprint, headline: str, article_text: str) -> str:
    payload = json.dumps([namespace, fingerprint, headline, article_text], ensure_ascii=False,
                         sort_keys=True, default=str)
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()


class InferenceCache:
    def __init__(self, path: Path | None = None):
        self.path = Path(path or CACHE_PATH)
        self._conn = None

    def _db(self):
        if self._conn is None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(self.path), timeout=60)
            self._conn.execute('PRAGMA journal_mode=WAL')
            self._conn.execute('CREATE TABLE IF NOT EXISTS results (key TEXT PRIMARY KEY, namespace TEXT, '
                               'payload TEXT NOT NULL, vector BLOB)')
        return self._conn

    def get(self, key: str):
        """(payload dict, vector or None), or None when absent or unreadable."""
        try:
            row = self._db().execute('SELECT payload, vector FROM results WHERE key = ?', (key,)).fetchone()
        except sqlite3.Error:
            return None
        if row is None:
            return None
        vector = np.load(io.BytesIO(row[1]), allow_pickle=False) if row[1] is not None else None
        return json.loads(row[0]), vector

    def put(self, key: str, namespace: str, payload: dict, vector: np.ndarray | None = None) -> None:
        blob = None
        if vector is not None:
            buffer = io.BytesIO()
            np.save(buffer, np.asarray(vector), allow_pickle=False)
            blob = buffer.getvalue()
        try:
            with self._db() as db:
                db.execute('INSERT OR REPLACE INTO results (key, namespace, payload, vector) VALUES (?, ?, ?, ?)',
                           (key, namespace, json.dumps(payload, ensure_ascii=False), blob))
        except sqlite3.Error:
            # A cache that cannot be written only costs speed.
            pass


_SHARED: InferenceCache | None = None


def shared() -> InferenceCache:
    global _SHARED
    if _SHARED is None or _SHARED.path != CACHE_PATH:
        _SHARED = InferenceCache(CACHE_PATH)
    return _SHARED
