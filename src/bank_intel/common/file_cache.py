"""One cache file in front of the many small JSON files the daily stages read.

7 Dec 2026: Windows scans each file as it is opened. Listing the 16,000 staged
articles took 1 second, but reading them one by one took 5.5 minutes, and Stage 1,
the completeness audit (16,000 ML files) and the brief builder each read a folder
that size, the brief builder more than once.

The cache keeps every file's bytes with its size, modified time and file id. A
file whose size, time or id has changed is read from disk again, so a caller gets
exactly what a direct read gives. Any cache problem falls back to a direct read:
the cache can make a run faster, never different. NEWS_FILE_CACHE=0 turns it off.
"""
from __future__ import annotations

import atexit
import os
from pathlib import Path
import sqlite3
import threading

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = PROJECT_ROOT / 'data' / 'runtime' / 'file_cache.sqlite3'
FLUSH_EVERY = 500


def _signature(stat: os.stat_result) -> tuple[int, int, int]:
    return stat.st_mtime_ns, stat.st_size, stat.st_ino


class FileCache:
    def __init__(self, db_path: Path | str | None = None, enabled: bool | None = None):
        self.db_path = Path(db_path or os.environ.get('NEWS_FILE_CACHE_DB') or DEFAULT_DB)
        self.enabled = (os.environ.get('NEWS_FILE_CACHE', '1') != '0') if enabled is None else enabled
        self.hits = 0
        self.misses = 0
        self._con: sqlite3.Connection | None = None
        self._pending: dict[str, tuple[int, int, int, bytes]] = {}
        self._lock = threading.Lock()

    def _connection(self) -> sqlite3.Connection | None:
        if not self.enabled:
            return None
        if self._con is None:
            try:
                self.db_path.parent.mkdir(parents=True, exist_ok=True)
                con = sqlite3.connect(str(self.db_path), timeout=30, check_same_thread=False)
                con.execute('pragma journal_mode=wal')
                con.execute('create table if not exists files (path text primary key, mtime_ns integer, '
                            'size integer, ino integer, data blob)')
                self._con = con
            except (sqlite3.Error, OSError):
                self.enabled = False
                return None
        return self._con

    def read_bytes(self, path: Path | str) -> bytes:
        path = Path(path)
        before = os.stat(path)  # a missing file raises here, as a direct read would
        key = os.path.normcase(os.path.abspath(path))
        with self._lock:
            con = self._connection()
            if con is not None:
                try:
                    row = con.execute('select mtime_ns, size, ino, data from files where path=?', (key,)).fetchone()
                except sqlite3.Error:
                    row = None
                if row is not None and tuple(row[:3]) == _signature(before):
                    self.hits += 1
                    return bytes(row[3])
        data = path.read_bytes()
        self.misses += 1
        # Keep only a read the file did not change under.
        if self.enabled and len(data) == before.st_size and _signature(os.stat(path)) == _signature(before):
            with self._lock:
                self._pending[key] = (*_signature(before), data)
                if len(self._pending) >= FLUSH_EVERY:
                    self._flush_locked()
        return data

    def read_text(self, path: Path | str, encoding: str = 'utf-8') -> str:
        """Path.read_text: strict decoding and universal newlines."""
        text = self.read_bytes(path).decode(encoding)
        return text.replace('\r\n', '\n').replace('\r', '\n') if '\r' in text else text

    def _flush_locked(self) -> None:
        if not self._pending:
            return
        rows = [(key, *values) for key, values in self._pending.items()]
        self._pending.clear()
        con = self._connection()
        if con is None:
            return
        try:
            with con:
                con.executemany('insert or replace into files values (?, ?, ?, ?, ?)', rows)
        except sqlite3.Error:
            pass  # another process holds the cache; the next run stores these

    def flush(self) -> None:
        with self._lock:
            self._flush_locked()

    def close(self) -> None:
        with self._lock:
            self._flush_locked()
            if self._con is not None:
                try:
                    self._con.close()
                except sqlite3.Error:
                    pass
                self._con = None


_DEFAULT: FileCache | None = None


def default_cache() -> FileCache:
    global _DEFAULT
    if _DEFAULT is None:
        _DEFAULT = FileCache()
        atexit.register(_DEFAULT.close)
    return _DEFAULT


def read_text(path: Path | str, encoding: str = 'utf-8') -> str:
    return default_cache().read_text(path, encoding)
