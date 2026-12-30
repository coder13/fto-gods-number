"""Independent check of the rank-ten partition *as recorded*, using the raw archives.

Requires NumPy, ranks.bin and the full uniform-runs directory. The optional
route audit uses zstd and nine separately kept .tar.zst files.
Does not rerun the search, check the numerical GPU counts, or prove PhaseTwo.
Run from the repository root with Python assertions enabled.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
from struct import Struct
import subprocess
import tarfile
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT/'upper/results/run32'


def hashes(path):
    lines = path.read_text().splitlines()
    out = {name: h for h, name in map(str.split, lines)}
    assert len(out) == len(lines)
    return out


def ranks(path):
    """Read nibbles in numerical order without a phase-one table or masks."""
    digest = sha256()
    ten, eleven = [], []
    base = 0
    with path.open('rb') as src:
        while data := src.read(4 << 20):
            digest.update(data)
            b = np.frombuffer(data, dtype=np.uint8)
            n = np.empty(len(b)*2, dtype=np.uint8)
            n[0::2], n[1::2] = b & 15, b >> 4
            assert n.max() <= 11
            ten.append((base + np.flatnonzero(n == 10)).astype(np.uint32))
            eleven.extend((base + np.flatnonzero(n == 11)).tolist())
            base += len(n)
    assert base == 1396 * 2956800
    original = (ROOT/'upper/results/descent.log').read_text()
    assert digest.hexdigest() + '  ranks.bin' in original.splitlines()
    return np.concatenate(ten), eleven


def classify(group, family, expected, limit, cap):
    fast = np.fromstring(group['fast'], dtype=np.int64, sep=' ').reshape(-1,3)
    ids, routes, left = fast.T
    assert len(ids) == len(expected) and len(group['fast'].splitlines()) == len(ids)
    assert np.array_equal(np.sort(ids), expected)
    assert ((0 <= routes) & (routes <= cap)).all()
    assert np.array_equal(routes == 0, left == -1)
    bound = 78975 if family == 'short' else 170783
    assert ((-1 <= left) & (left <= 960 * bound)).all()
    # Match every identity and route count against the actual input file.
    plans = group['plans']
    assert Struct('<4sII').unpack_from(plans) == (b'PLS1',len(ids),bound)
    offset = 12 + 4*bound + 12*960
    read = Struct('<II').unpack_from
    for slot, size in zip(ids.tolist(),routes.tolist()):
        assert read(plans,offset) == (slot,size)
        offset += 8 + 12*size
    assert offset == len(plans)
    detail = {}
    for line in group['refined'].splitlines():
        if b'refine words' not in line:
            continue
        s, tests, unresolved = map(int, re.fullmatch(
            rb'slot (\d+) refine words \d+ oriented pairs (\d+) lift tests \d+ '
            rb'unresolved pairs \d+ unresolved triples (\d+) per orientation .*', line).groups())
        assert s not in detail and tests > 0
        detail[s] = (tests, unresolved)
    direct = ids[left == 0].tolist()
    refined, pending = [], {}
    for i in np.flatnonzero(left != 0):
        s, k = int(ids[i]), int(left[i])
        if 0 < k <= limit:
            tests, unresolved = detail.pop(s)
            assert tests == 12*k and 0 <= unresolved <= 81*tests
            if unresolved == 0:
                refined.append(s)
                continue
            pending[s] = unresolved
        else:
            pending[s] = -1
    assert not detail
    cleared = direct + refined
    assert sorted(cleared) == sorted(map(int,group['passed'].split()))
    assert sorted(pending.items()) == sorted((int(t[0]),int(t[3]))
        for t in map(bytes.split,group['open'].splitlines()))
    return cleared, pending, Counter({family+'_direct':len(direct),family+'_refined':len(refined)})


def check_routes(directory, raw):
    routes = {}
    for line in (RESULTS/'routes766.txt').read_text().splitlines():
        tag, plan, witness, _, count = line.split()
        assert raw[tag+'.plans'] == plan and tag not in routes
        routes[tag] = (witness, int(count))
    assert len(routes) == 863
    archives = hashes(RESULTS/'archives.sha256')
    del archives['evidence32.tar.zst']
    total = 0
    for fn, checksum in sorted(archives.items()):
        path = directory/fn
        digest = sha256()
        with path.open('rb') as source:
            while buf := source.read(4 << 20):
                digest.update(buf)
        assert digest.hexdigest() == checksum
        # Read route bytes directly without extracting archive paths.
        with subprocess.Popen(['zstd','-dc',str(path)],stdout=subprocess.PIPE) as process:
            with tarfile.open(fileobj=process.stdout,mode='r|') as archive:
                for entry in archive:
                    assert entry.isfile()
                    if entry.name.endswith('.routes'):
                        h, count = routes.pop(Path(entry.name).stem)
                        blob = archive.extractfile(entry).read()
                        assert len(blob) == 5*count and sha256(blob).hexdigest() == h
                        total += count
            assert not process.stdout.read().strip(b'\0')
            assert process.wait() == 0
    assert not routes and total == 496473347
    print('Archived route records',total,flush=True)


def verify(directory, rankpath, archives):
    ten, eleven = ranks(rankpath)
    lean = (ROOT/'lean/Fto/RareSlots.lean').read_text()
    rare = list(map(int,re.search(r'def rareSlots : List Slot := \[([0-9,\s]+)\]',lean)[1].split(',')))
    assert len(ten) == 25085166 and len(rare) == 18 and len(set(rare)) == 18 and eleven == rare[15:]
    print('Packed ranks match, rank ten',len(ten),'rank eleven',eleven,flush=True)
    raw = hashes(RESULTS/'raw.sha256')
    if archives:
        check_routes(archives,raw)
    assert len(raw) == 5663
    def load(label):
        records = {}
        suffixes = 'plans fast pairs refined passed open'
        if label.startswith('a'):
            suffixes += ' starts starts.open done left finish'
        for suffix in suffixes.split():
            name = label+'.'+suffix
            blob = (directory/name).read_bytes()
            assert sha256(blob).hexdigest() == raw.pop(name), name
            if suffix != 'pairs':
                records[suffix] = blob
        return records

    totals, missing, starts, index, batches = Counter(), [], Counter(), 0, 0
    labels = [k.split('.')[0] for k in raw if k.endswith('.done')]
    for label in sorted(labels,key=lambda k:int(k[1:].split('-')[0])):
        lo,hi = map(int,label[1:].split('-'))
        assert lo == index < hi <= 766
        index = hi
        batches += 1
        solved, pool = [], []
        for i in range(lo,hi):
            block = ten[32768*i:32768*(i+1)]
            ok, more, counts = classify(load('r'+str(i)), 'short', block, 10000, 20)
            totals.update(counts)
            solved.extend(ok)
            pool.extend(more)
        g = load(label)
        ok, rest, counts = classify(g,'all',sorted(pool),200000,32)
        totals.update(counts)
        solved.extend(ok)
        current = Counter(g['starts'].splitlines())
        starts.update(current)
        counts = Counter(int(line.split()[0]) for line in g['starts'].splitlines())
        assert counts == {s:n for s,n in rest.items() if n > 0}
        assert sorted((s,n,0) for s,n in counts.items()) == sorted(
            tuple(map(int,row.split())) for row in g['finish'].splitlines())
        assert not g['starts.open']
        solved.extend(counts)
        left = sorted(s for s,n in rest.items() if n == -1)
        assert sorted(solved) == list(map(int,g['done'].split()))
        assert left == sorted(map(int,g['left'].split()))
        assert np.array_equal(sorted(solved+left),ten[32768*lo:32768*hi])
        totals.update(pointwise=len(counts), deferred=len(left))
        missing.extend(left)
        if not batches % 12 or index == 766:
            print('Verified through block',index-1,flush=True)
    assert index == 766 and batches == 97 and sorted(missing) == rare[:15]
    assert not raw
    unique = (RESULTS/'pointwise766.starts').read_bytes().splitlines()
    rebuilt = Counter(unique)
    for line in (RESULTS/'duplicates.txt').read_text().splitlines():
        rebuilt[unique[int(line.split()[1])]] += 1
    assert rebuilt == starts and len(starts) == len(unique) == 110361 and sum(starts.values()) == 112691
    assert sum(totals.values()) == len(ten)
    print('Slot totals',dict(totals))
    print('Exact identities verified against rank file, rare list and catalogue, residual occurrences',
          sum(starts.values()),'distinct',len(starts))
    print('All 5663 file hashes and all 863 plan ID sequences matched')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('ranks',type=Path)
    parser.add_argument('--archives', type=Path)
    args = parser.parse_args()
    verify(args.directory,args.ranks,args.archives)
