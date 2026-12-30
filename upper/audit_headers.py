"""Reconstruct both failure sets from native actions and audit every plan header.

Run in data/upper after rank_checkpoint.py, with the same --until value.
No imports from the solver. Complete-key flags remain a separate input.
"""
from argparse import ArgumentParser
from array import array
from hashlib import sha256
from pathlib import Path
from struct import unpack
import re
import sys

from all_blocks import file
from corner_span import SITES, inv, perm, SRC
from convert import native
from uniform_blocks import DB, block, path
from rank_checkpoint import batches
from route_page import GROUP, REL, IDENTITY, tip_image

M = 369600
SOLVER = [36+native[f] for f in (1,2,4,7)]
TR = bytes(SITES.index(36+3*(f-36)+j) for f in SOLVER for j in range(3))


def balanced():
    # Three subsets numbered in increasing bitmask order. The last
    # three sites have the fourth colour. The first index varies fastest.
    masks = [[i for i in range(1<<n) if i.bit_count()==3] for n in [12,9,6]]
    xs = [None]*M
    def visit(k,sites,z,j,stride):
        if k == 3:
            assert len(sites) == 3 and xs[j] is None
            xs[j] = z + sum(3 << (2*i) for i in sites)
            return
        for r,mask in enumerate(masks[k]):
            rest = [i for b,i in enumerate(sites) if not mask>>b&1]
            v = z + sum(k << (2*i) for b,i in enumerate(sites) if mask>>b&1)
            visit(k+1,rest,v,j+r*stride,stride*len(masks[k]))
    visit(0,list(range(12)),0,0,1)
    assert len(set(xs)) == M
    return xs


def pieces(k):
    p,c = GROUP[0,k]
    g = perm(inv(TR),perm(tip_image(p(IDENTITY),SITES),TR))
    colour = [SOLVER.index(c[f]) for f in SOLVER]
    # A disjoint contribution for each six-bit group of three colours.
    def part(t,x):
        return sum(colour[(x >> (2*(i%3))) & 3] << (2*j)
                   for j,i in enumerate(g) if i//3 == t)
    return [[part(t,x) for x in range(64)] for t in range(4)]


def columns():
    text = (SRC/'CornerSpan.lean').read_text()
    bits = int(re.search('def fixedBits : Nat := (0x[0-9a-f]+)',text)[1],16)
    native_words = [bytes(bits >> (48*i+4*j) & 15 for j in range(12)) for i in range(960)]
    assert len(set(native_words)) == 960
    raw = b''.join(perm(inv(TR),perm(x,TR)) for x in native_words)
    print('corner columns',len(native_words),sha256(raw).hexdigest(),flush=True)
    return raw


def read(name):
    raw = Path(name).read_bytes()
    print('source',name,len(raw),sha256(raw).hexdigest(),flush=True)
    return memoryview(raw).cast('I')


def headers():
    a = read('anchors.bin')
    counts = read(DB)
    assert len(counts) == 4*27*M and a[0] == 0x414e4331
    ranks = a[-24*M-(1<<24):-24*M]
    sym = a[-24*M:]
    short = []
    for q in range(27):
        offset = 3+24*16+82*q+1
        if sum(1<<j for j in set(a[offset:offset+81])) == 526334:
            short.append(q)
    assert short == [1,2,3,4,5,6,7,8,10,11,19]
    xs = balanced()
    assert all(ranks[v] == j for j,v in enumerate(xs))
    flags = bytearray(M)
    for q in range(27):
        tag = 3 if q in short else 2
        for j,x in enumerate(counts[4*q*M:4*(q+1)*M:4]):
            if x:
                flags[j] |= tag
    all_flags = bytearray(M)
    used = set()
    for k in REL:
        a0,a1,a2,a3 = pieces(k)
        img = array('I',(ranks[a0[x&63] | a1[x>>6&63] | a2[x>>12&63] | a3[x>>18]]
                         for x in xs))
        assert len(set(img)) == M
        hits = [t for t in range(24) if sym[t*M:(t+1)*M] == img]
        assert len(hits) == 1 and hits[0] not in used
        used.add(hits[0])
        for j,v in enumerate(img):
            all_flags[j] |= flags[v]
    assert len(used) == 24
    print('native symmetry images',M*len(used),flush=True)
    fixed = columns()
    for bit,n in [(1,78975),(2,170783)]:
        failures = array('I',(x for j,x in enumerate(xs) if all_flags[j]&bit))
        assert len(failures) == n
        data = failures.tobytes()+fixed
        print('failures',n,'header',sha256(data).hexdigest(),flush=True)
        yield n,data


def audit(src,h,size):
    n,data = h
    with src.open('rb') as stream:
        assert unpack('<III',stream.read(12)) == (0x31534c50,size,n),src
        assert stream.read(len(data)) == data,src


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--until',type=int,required=True)
    args = parser.parse_args()
    assert __debug__ and sys.byteorder == 'little' and array('I').itemsize == 4
    assert 0 < args.until <= 766
    short,full = headers()
    groups = list(batches(args.until))
    for i in range(args.until):
        audit(path(i,'plans'),short,len(block(i)))
    for i,j in groups:
        group = f'{i}-{j}'
        audit(file(group,'plans'),full,sum(len(path(b,'open').read_bytes().splitlines()) for b in range(i,j)))
    print('verified headers',args.until,'short',len(groups),'all-shape')
