"""Materialize verified compact snapshots one family at a time for ledger replay."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from runpod_compact_pull import Store


def ready(root, results, store):
    done = {int(s.split()[0]) for s in (results / 'completed.tsv').read_text().splitlines()[1:] if s}
    audited = {int(s.split()[1]) for s in (root / 'audit.log').read_text().splitlines()
               if s.startswith('audited ') and 'verified 11520' in s}
    out = []
    for line in (root / 'search.log').read_text().splitlines():
        m = re.match(r'supplied (\d+) 23 (\d+)', line)
        if not m:
            continue
        i, count = map(int, m.groups())
        if i in done or i not in audited:
            continue
        shards = [n for n in store.names(i) if re.fullmatch(
            rf'data/search/axis{i}\.23/[0-9]{{7}}\.json', n)]
        if len(shards) >= count:
            out.append(i)
    return list(dict.fromkeys(out))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--snapshot', type=Path, required=True)
    p.add_argument('--seeds', type=Path, required=True)
    p.add_argument('--results', type=Path, required=True)
    p.add_argument('--limit', type=int, default=5)
    a = p.parse_args()
    if a.limit < 1:
        p.error('limit must be positive')
    store = Store(a.snapshot)
    try:
        ids = ready(a.snapshot, a.results, store)[:a.limit]
        print('ready', *ids, flush=True)
        for i in ids:
            with TemporaryDirectory(prefix='fto-replay-') as tmp:
                root = Path(tmp)
                for name in store.names(i):
                    path = root / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(store.get(name))
                subprocess.run([sys.executable, '-B',
                    str(Path(__file__).with_name('ingest_target_results.py')),
                    '--seeds', str(a.seeds.resolve()), '--search', str(root / 'data/search'),
                    '--results', str(a.results.resolve()), str(i)], check=True)
    finally:
        store.close()


if __name__ == '__main__':
    main()
