"""Bind remote route and sample reports to the local rank-ten files.

From data/upper, use routes with a route_queue manifest, or samples with
the concatenated sample_uniform logs. A partial run must end at a batch
boundary. The default checks the full expected file sequence.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from route_queue import names
from sample_uniform import choose
from uniform_blocks import ROOT, N, WIDTH


def routes(report, until):
    src = iter(report.splitlines())
    short = extended = words = files = 0
    for name in names(until):
        tag, plan, proof, count, moves = next(src).split()
        assert tag == name and len(proof) == 64 and bytes.fromhex(proof).hex() == proof
        data = (ROOT/(tag+'.plans')).read_bytes()
        assert sha256(data).hexdigest() == plan, tag
        magic, n, failures = unpack_from('<III',data)
        basic = tag.startswith('r')
        assert (magic,n,failures) == (0x31534c50,int(count),78975 if basic else 170783)
        # There are two uint32 fields for each slot and 12 bytes per
        # gather, independently of the way the rows were split.
        assert len(data) == 12+4*failures+960*12+8*n+12*int(moves)
        assert 0 <= int(moves) <= n*(20 if basic else 32)
        if basic:
            short += n
        else:
            extended += n
        files += 1
        words += int(moves)
    assert next(src,None) is None and short == min(until*WIDTH,N)
    print('files',files,'short',short,'all-shape',extended,'words',words)


def samples(report, until):
    done = size = empty = live = absent = 0
    for line in report.splitlines():
        start, stop = map(int,line.split()[:2])
        assert done == start < stop <= until
        rows = [(i,*r) for i in range(start,stop) for r in choose(i,False)]
        raw = ''.join(f'{i} {s} {n} {c}\n' for i,s,n,c in rows).encode()
        z = sum(r[-1]==0 for r in rows)
        p = sum(r[-1]>0 for r in rows)
        m = len(rows)-z-p
        assert line == (f'{start} {stop} matched {len(rows)} zeros {z} positive {p} '
                        f'missing {m} sha256 {sha256(raw).hexdigest()}'), start
        done = stop
        size += len(rows)
        empty += z
        live += p
        absent += m
    assert done == until
    print('blocks',done,'sample',size,'zeros',empty,'positive',live,'missing',absent)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('check',choices=['routes','samples'])
    parser.add_argument('log',type=Path)
    parser.add_argument('--until',type=int,default=766)
    a = parser.parse_args()
    assert __debug__ and 0 < a.until <= 766
    data = a.log.read_bytes()
    {'routes':routes,'samples':samples}[a.check](data.decode(),a.until)
    print('matched sha256',sha256(data).hexdigest())
