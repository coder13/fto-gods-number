"""Independently replay the selected-family positive evidence.

This checks supplied solutions only. It cannot certify the puzzle's diameter.
The handoff archive is needed for the original pilot ledgers.
"""
import argparse
import gzip
import hashlib
from pathlib import Path, PurePosixPath
import re
import tarfile
from tempfile import TemporaryDirectory

import ledger
import target_ledger
from model import play, require, solved
from run import parse
from positive_bank import select


def unpack_families(archive, dest, ids):
    pattern = re.compile(r'(?:data/search/)?axis(\d+)\.(22|23)/'
                         r'(plan|ahead|assist|\d{7})\.json')
    with tarfile.open(archive) as t:
        for m in t:
            match = pattern.fullmatch(m.name)
            if not match or int(match[1]) not in ids or not m.isfile():
                continue
            name = f'axis{match[1]}.{match[2]}/{match[3]}.json'
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            data = t.extractfile(m).read()
            if path.exists():
                require(path.read_bytes() == data, 'conflicting archive receipt')
            else:
                path.write_bytes(data)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot-archive', type=Path, required=True)
    p.add_argument('--results', type=Path,
                   default=Path(__file__).parent / 'results/runpod-a40')
    p.add_argument('--completed', type=Path,
                   help='frozen completed.tsv snapshot (defaults to the live ledger)')
    a = p.parse_args()
    require(__debug__, 'enable assertions')
    pilot = Path(__file__).parent / 'results/pilot24/index-at-handoff.tsv'
    rows = [s.split() for s in pilot.read_text().splitlines()[1:]]
    completed = [s.split() for s in (a.completed or a.results/'completed.tsv').read_text().splitlines()[1:]]
    require(len({int(r[0]) for r in rows + completed}) == len(rows) + len(completed),
            'duplicate family')
    bases = target_ledger.catalogue_bases()
    verified = 0
    with tarfile.open(a.pilot_archive) as archive:
        for i, fingerprint, body, positions, depth, n23, sha in rows:
            i = int(i)
            data = archive.extractfile(f'ledger/{i}.txt.gz').read()
            require(hashlib.sha256(data).hexdigest() == sha, 'pilot file hash')
            record = ledger.verify(i, data)
            require(record[1:4] == (fingerprint, body, int(positions)) and
                    record[4:6] == (int(depth), int(n23)), 'pilot index mismatch')
            if i >= 31:
                require(record[2] == play(solved, parse(bases[i]))[24:].hex(), 'pilot body mismatch')
            verified += 1
            print('verified pilot', i, flush=True)
    historical = {}
    with TemporaryDirectory(prefix='fto-positive-audit-') as tmp:
        root = Path(tmp)
        with tarfile.open(a.results/'batch1-replays.tar.gz') as archive:
            for m in archive:
                match = re.fullmatch(r'replay(\d+)\.tsv', m.name)
                if match and m.isfile():
                    i = int(match[1])
                    path = root / f'{i}.tsv'
                    path.write_bytes(archive.extractfile(m).read())
                    historical[i] = path
        for i in (1120, 1245, 1408):
            path = root / f'{i}.tsv'
            with gzip.open(a.results/f'replay{i}.tsv.gz', 'rb') as f:
                path.write_bytes(f.read())
            historical[i] = path
        search, seed = root/'search', root/'seed'
        search.mkdir()
        seed.mkdir()
        special = {1112, 1176, 1157}
        for name in ('hist1112-depth22.tar.gz', 'target-prefix-1176-1157.tar.gz'):
            unpack_families(a.results/name, search, special)
        unpack_families(a.results/'next-batch-seeds.tar.gz', seed, special)
        bank = select(special)
        for i in special:
            key = f'data/pilot/axis{i}.tsv'
            if key in bank:
                (root/f'axis{i}.tsv').write_bytes(bank[key])
        for raw_i, depth, evidence in completed:
            i, depth = int(raw_i), int(depth)
            require(i in bases and depth <= 23, 'invalid completed family')
            if evidence.startswith('target-ledgers/'):
                data = (a.results/evidence).read_bytes()
            elif evidence == 'positive1179.txt.gz':
                data = (a.results/evidence).read_bytes()
            elif i in historical:
                data = ledger.collect(i, bases[i], [historical[i]])
            elif i in special:
                extra = root/f'axis{i}.tsv'
                data, _ = target_ledger.collect(i, bases[i], search, seed,
                                                extra if extra.exists() else None)
            else:
                raise ValueError(f'no replay source for family {i}')
            record = target_ledger.verify_family(i, data)
            require(record[4] <= depth, 'recorded move limit exceeded')
            verified += 1
            print('verified completed', i, flush=True)
    require(verified == len(rows) + len(completed), 'incomplete audit')
    print('VERIFIED', verified, 'selected families,', verified*11520,
          'family rows; positive solutions only', flush=True)


if __name__ == '__main__':
    main()
