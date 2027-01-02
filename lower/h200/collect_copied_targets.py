"""Ingest copied, independently audited target families.

The copied search log identifies the stopping shard count. The ledger builder
still reconstructs and replays every position and binds it to the catalogue.
Partial copies are left for a later invocation.
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys


def ready(snapshot, results):
    completed = (results / 'completed.tsv').read_text().splitlines()[1:]
    done = {int(line.split()[0]) for line in completed if line}
    audited = {int(line.split()[1]) for line in
               (snapshot / 'audit.log').read_text().splitlines()
               if line.startswith('audited ')}
    found = []
    for line in (snapshot / 'search.log').read_text().splitlines():
        m = re.match(r'supplied (\d+) 23 (\d+)', line)
        if not m:
            continue
        family, count = map(int, m.groups())
        folder = snapshot / f'data/search/axis{family}.23'
        if (family not in done and family in audited
                and len(list(folder.glob('[0-9]*.json'))) >= count):
            found.append(family)
    return list(dict.fromkeys(found))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--snapshot', type=Path, required=True)
    ap.add_argument('--seeds', type=Path, required=True)
    ap.add_argument('--results', type=Path, required=True)
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    ids = ready(a.snapshot, a.results)
    print('ready', *ids, flush=True)
    if ids and not a.list:
        subprocess.run([
            sys.executable, '-B', str(Path(__file__).with_name('ingest_target_results.py')),
            '--seeds', str(a.seeds), '--search', str(a.snapshot / 'data/search'),
            '--results', str(a.results), *map(str, ids)
        ], check=True)


if __name__ == '__main__':
    main()
