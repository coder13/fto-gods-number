"""Copy immutable search receipts into a compressed local SQLite store.

This observer never stops or deletes a pod. Existing loose receipts remain
readable and untouched. A final snapshot is published only after comparing
all receipt hashes with the provider's copy.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import signal
import sqlite3
import time
import zlib

import runpod_delta_pull as delta
from runpod_guard import Runpod, timeout, validate
from runpod_pull import verify_identity


class Store:
    def __init__(self, root):
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.root / 'receipts.sqlite3')
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.execute('CREATE TABLE IF NOT EXISTS receipts '
                        '(path TEXT PRIMARY KEY, sha BLOB NOT NULL, data BLOB NOT NULL)')
        self.db.commit()

    def path(self, name):
        if not delta.PATTERN.fullmatch(name):
            raise ValueError('invalid receipt path')
        p = self.root / name
        if p.is_symlink() or self.root not in p.resolve().parents:
            raise ValueError('unsafe receipt path')
        return p

    def has(self, name):
        return self.path(name).is_file() or self.db.execute(
            'SELECT 1 FROM receipts WHERE path=?', (name,)).fetchone() is not None

    def put(self, rows):
        with self.db:
            for name, raw in rows.items():
                self.path(name)
                sha = hashlib.sha256(raw).digest()
                old = self.db.execute('SELECT sha FROM receipts WHERE path=?', (name,)).fetchone()
                if old:
                    if old[0] != sha:
                        raise ValueError('changed immutable receipt')
                else:
                    self.db.execute('INSERT INTO receipts VALUES (?,?,?)',
                                    (name, sha, zlib.compress(raw, 6)))

    def get(self, name):
        p = self.path(name)
        if p.is_file():
            return p.read_bytes()
        row = self.db.execute('SELECT sha,data FROM receipts WHERE path=?', (name,)).fetchone()
        if not row:
            raise ValueError('missing receipt')
        raw = zlib.decompress(row[1])
        if hashlib.sha256(raw).digest() != row[0]:
            raise ValueError('corrupt stored receipt')
        return raw

    def names(self, family):
        prefix = f'data/search/axis{family}.'
        names = {r[0] for r in self.db.execute(
            'SELECT path FROM receipts WHERE path >= ? AND path < ?', (prefix, prefix + '\uffff'))}
        for d in (self.root / 'data/search').glob(f'axis{family}.*'):
            for p in d.glob('*.json'):
                name = str(p.relative_to(self.root))
                self.path(name)
                names.add(name)
        return sorted(names)

    def close(self):
        self.db.close()


def fetch(call, pod, store, names):
    size, budget, pos, split = 32, 1200000, 0, False
    while pos < len(names):
        batch = names[pos:pos + size]
        try:
            data = delta.execute(call, pod, 'fetch', json.dumps(batch, separators=(',', ':')))
        except (delta.TooLarge, TimeoutError):
            if len(batch) == 1:
                raise
            size, split = len(batch) // 2, True
            continue
        if not isinstance(data, dict) or set(data) != set(batch):
            raise ValueError('incomplete receipt page')
        raw = {name: data[name].encode() for name in batch}
        store.put(raw)
        used = sum(map(len, raw.values()))
        pos += len(batch)
        if used:
            if split:
                budget = min(budget, max(1, used * 3 // 2))
            size = max(1, min(80, 2 * size, budget * len(batch) // used))
        split = False


def verify(call, pod, store, names):
    pos, size = 0, 2048
    while pos < len(names):
        batch = names[pos:pos + size]
        raw = base64.b64encode(zlib.compress(json.dumps(batch).encode())).decode()
        try:
            remote = delta.execute(call, pod, 'digest',
                                   *(raw[j:j + 4000] for j in range(0, len(raw), 4000)))
        except (delta.TooLarge, TimeoutError):
            if len(batch) == 1:
                raise
            size = len(batch) // 2
            continue
        h = hashlib.sha256()
        for name in batch:
            h.update(name.encode() + b'\0' + hashlib.sha256(store.get(name)).digest())
        if remote != h.hexdigest():
            raise ValueError('remote receipt digest mismatch')
        pos += len(batch)


def index(call, pod, jobs, subset):
    try:
        request = json.dumps(subset, separators=(',', ':'))
        result = delta.execute(call, pod, 'index',
                               *(request[i:i + 4000] for i in range(0, len(request), 4000)))
    except (delta.TooLarge, TimeoutError):
        if len(subset) < 2:
            raise
        mid = len(subset) // 2
        yield from index(call, pod, jobs, subset[:mid])
        yield from index(call, pod, jobs, subset[mid:])
        return
    remote, files, done, digest, logs = result
    if (remote != jobs or files != sorted(set(files)) or type(done) != bool or
            not set(logs) <= set(delta.LOGS) or (done and 'exitcode' not in logs)):
        raise ValueError('invalid remote index')
    if any(not delta.PATTERN.fullmatch(f) or int(delta.PATTERN.fullmatch(f)[1]) not in subset
           for f in files):
        raise ValueError('unexpected remote receipt')
    yield files, done, logs


def copy(call, pod, name, store, jobs):
    verify_identity(call, pod, name)
    files, finished, logs = [], True, {}
    for part, done, part_logs in index(call, pod, jobs, jobs):
        files.extend(part)
        finished = finished and done
        logs = part_logs
    files = sorted(set(files))
    missing = [name for name in files if not store.has(name)]
    fetch(call, pod, store, missing)
    if finished:
        verify(call, pod, store, files)
    for name, raw in logs.items():
        if name != 'exitcode':
            delta.install(store.root, name, base64.b64decode(raw, validate=True))
    if finished:
        delta.install(store.root, 'exitcode', base64.b64decode(logs['exitcode'], validate=True))
    return len(missing), finished


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('manifest', type=Path)
    ap.add_argument('pod')
    ap.add_argument('name')
    ap.add_argument('dest', type=Path)
    a = ap.parse_args()
    validate(a.pod, a.name)
    jobs = json.loads(a.manifest.read_text())
    if (not isinstance(jobs, list) or not jobs or len(set(jobs)) != len(jobs) or
            any(type(i) != int or i < 31 for i in jobs)):
        ap.error('invalid manifest')
    signal.signal(signal.SIGALRM, timeout)
    store, call = Store(a.dest), Runpod()
    try:
        while True:
            try:
                n, done = copy(call, a.pod, a.name, store, jobs)
                print(time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()),
                      'new receipts', n, 'finished', done, flush=True)
                if done:
                    return
            except ValueError as exc:
                print('validation failed', str(exc), 'pod retained', flush=True)
                raise
            except Exception as exc:
                print('copy retry', type(exc).__name__, flush=True)
            time.sleep(120)
    finally:
        call.close()
        store.close()


if __name__ == '__main__':
    main()
