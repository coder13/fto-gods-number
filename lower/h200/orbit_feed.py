"""Materialize the frozen positive evidence as FTO1 inputs for kernel replay.

This is a format and identity check. The generated Lean certificates check
the actual words. The original full two-model audit stays independent.
"""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import tarfile
from tempfile import TemporaryDirectory

from audit_positive_catalogue import unpack_families
import ledger
from model import play, require, solved
from positive_bank import select
from run import parse
import target_ledger

ROOT = Path(__file__).resolve().parent/'results'
SOURCE = ROOT/'runpod-a40'
PILOT = ROOT/'pilot24'
SNAPSHOT = ROOT/'audits/20261231-1427'
NEIGHBORS = ROOT/'neighbors-20261231'


def historical(tmp, bases):
    """Recreate the 15 ledgers that predate compact target recording."""
    with tarfile.open(SOURCE/'batch1-replays.tar.gz') as archive:
        for member in archive:
            match = re.fullmatch(r'replay(\d+)\.tsv', member.name)
            if match and member.isfile():
                i = int(match[1])
                path = tmp/f'{i}.tsv'
                path.write_bytes(archive.extractfile(member).read())
                yield i, ledger.collect(i, bases[i], [path])
    for i in (1120, 1245, 1408):
        path = tmp/f'{i}.tsv'
        path.write_bytes(gzip.decompress((SOURCE/f'replay{i}.tsv.gz').read_bytes()))
        yield i, ledger.collect(i, bases[i], [path])
    search, seed = tmp/'search', tmp/'seed'
    search.mkdir()
    seed.mkdir()
    ids = {1112, 1176, 1157}
    for name in ('hist1112-depth22.tar.gz', 'target-prefix-1176-1157.tar.gz'):
        unpack_families(SOURCE/name, search, ids)
    unpack_families(SOURCE/'next-batch-seeds.tar.gz', seed, ids)
    bank = select(ids)
    for i in sorted(ids):
        key = f'data/pilot/axis{i}.tsv'
        extra = None
        if key in bank:
            extra = tmp/f'axis{i}.tsv'
            extra.write_bytes(bank[key])
        data, _ = target_ledger.collect(i, bases[i], search, seed, extra)
        yield i, data


def sources():
    bases = target_ledger.catalogue_bases()
    def expected(i):
        return play(solved, parse(bases[i]))[24:].hex()
    with tarfile.open(PILOT/'ledger-handoff.tar.gz') as archive:
        with (PILOT/'index-at-handoff.tsv').open() as f:
            for r in csv.DictReader(f, delimiter='\t'):
                i = int(r['family'])
                data = archive.extractfile(f'ledger/{i}.txt.gz').read()
                require(hashlib.sha256(data).hexdigest()==r['file_sha256'], 'pilot checksum')
                body = r['native_body_hex']
                require(i < 31 or expected(i)==body, 'pilot catalogue')
                yield i, body, data
    with TemporaryDirectory() as name:
        old = dict(historical(Path(name), bases))
    require(len(old)==15, 'historical count')
    with (SNAPSHOT/'completed.tsv').open() as f:
        for row in csv.DictReader(f, delimiter='\t'):
            i = int(row['family'])
            if i in old:
                data = old.pop(i)
            else:
                name = row['evidence']
                require(name in {f'target-ledgers/{i}.txt.gz',f'positive{i}.txt.gz'}, 'source name')
                data = (SOURCE/name).read_bytes()
            yield i, expected(i), data
    require(not old, 'unaccounted historic file')
    for j, row in enumerate(json.loads((NEIGHBORS/'manifest.json').read_text())['certificates']):
        data = (NEIGHBORS/row['file']).read_bytes()
        require(hashlib.sha256(data).hexdigest()==row['sha256'], 'neighbor checksum')
        yield 1438+j, row['body'], data
    yield 1446, solved[24:].hex(), (ROOT/'solved-body.txt.gz').read_bytes()
    q33 = (ROOT/'six-samples/eight33-c/words.tsv').read_text().split()[1]
    yield 1447, q33[48:], (ROOT/'six-body33/ledger.txt.gz').read_bytes()


def generate(dest):
    dest.mkdir()
    bodies = {}
    orbits = set()
    for i, body, data in sources():
        require(i not in bodies and data, 'repeated ID or missing data')
        raw = gzip.decompress(data)
        require(raw.startswith(b'FTO1 '+body.encode()+b'\n') and raw.count(b'\n')==11521
                and raw.endswith(b'\n') and len(bytes.fromhex(body))==36, 'body or row count')
        key = ledger.fingerprint(bytes.fromhex(body))
        require(key not in orbits, 'duplicate body orbit')
        orbits.add(key)
        bodies[i] = body
        (dest/f'{i}.txt.gz').write_bytes(data)
        if len(bodies)%128==0:print('prepared', len(bodies), flush=True)
    require(set(bodies)==set(range(1448)), 'wrong complete family IDs')
    with (dest/'feed.tsv').open('x') as f:
        print('id\tpath\tbody', file=f)
        for i, body in sorted(bodies.items()):
            print(f'{i}\t{i}.txt.gz\t{body}', file=f)
    print('prepared',len(bodies),'distinct bodies for Lean')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path)
    generate(p.parse_args().directory)
