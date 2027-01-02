"""Exact B04 ≤13 body alignments followed by the pinned corner-only bank."""
from collections import Counter
from itertools import product
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from global_checker_body_corner_gate import (
    HERE, BANK, BANK_HASH, TARGET, half_input, corner_tree, frames, identity,
    moves, play, rotations, step, undo, rename, check, allow,
)


def unpack(w, n):
    return tuple((w >> (4*i)) & 15 for i in range(n))


def shallow_check(exe):
    # Independent Cartesian enumeration, comparing the full starting-corner
    # union by goal. The bridge here has 1+1+1 slots.
    x = play(frames[0], (1,10,3))
    raw = half_input(x, 1) + ' ' + ' '.join(map(str, x[24:]))
    proc = subprocess.run([exe], input=raw, text=True, capture_output=True,
                          check=True, timeout=10)
    got = set()
    for line in proc.stdout.splitlines():
        owner,f,dl,l,m,dr,r = map(int,line.split())
        if owner: continue
        w = unpack(l,dl) + (() if m==16 else (m,)) + tuple(undo(unpack(r,dr)))
        y = play(frames[f], undo(w))
        assert y[24:] == x[24:] and play(y,w) == frames[f]
        got.add((f,y[:24]))
    expected = set()
    for n in range(4):
        for w in product(range(16), repeat=n):
            for f,g in enumerate(frames):
                y = play(g, undo(w))
                if y[24:] == x[24:]:
                    expected.add((f,y[:24]))
    assert got == expected, (len(got),len(expected))
    return len(got)


def main():
    start = perf_counter()
    label, ident, h, known = TARGET.read_text().split()
    target = bytes.fromhex(h)
    assert label == 'B04' and check(target, tuple(int(c,16) for c in known), 21) in frames
    corners = set(corner_tree())
    raw = BANK.read_bytes()
    assert sha256(raw).hexdigest() == BANK_HASH
    bank = {bytes.fromhex(c):tuple(int(m,16) for m in w)
            for c,w in json.loads(gzip.decompress(raw))['solutions'].items()}
    assert len(corners) == len(bank) == 11520
    assert min(len(w) for w in bank.values() if w) == 9
    # This independently planted 13-turn transport tests the entire bridge.
    control_word = [0]
    for _ in range(12):
        a = control_word[-1]
        control_word.append(next(m for m in range(16)
                                 if allow[16*a+m] and allow[16*m+a]))
    control = play(frames[0], undo(control_word))
    with tempfile.TemporaryDirectory(prefix='fto-body-13-') as td:
        exe = Path(td)/'join'
        subprocess.run(['c++','-O3','-std=c++17',
                        str(HERE/'global_checker_body_corner_13.cpp'),'-o',str(exe)],
                       check=True, timeout=30)
        shallow_keys = shallow_check(exe)
        data = half_input(target, 6) + ' ' + ' '.join(map(str,control[24:]))
        proc = subprocess.run([exe], input=data, text=True, capture_output=True,
                              check=True, timeout=60)
    align = {}
    by_length = Counter()
    controls = 0
    planted_word_found = False
    for line in proc.stdout.splitlines():
        owner,f,dl,l,m,dr,r = map(int,line.split())
        w = unpack(l,dl) + (() if m==16 else (m,)) + tuple(undo(unpack(r,dr)))
        assert len(w) <= 13
        if owner == 1:
            assert play(control,w)[24:] == frames[f][24:]
            controls += 1
            planted_word_found |= f == 0 and w == tuple(control_word)
            continue
        assert owner == 0 and play(target,w)[24:] == frames[f][24:]
        by_length[len(w)] += 1
        key = (f,play(identity,w)[:24])
        if key not in align or (len(w),w)<(len(align[key]),align[key]):
            align[key] = w
    assert controls > 0 and planted_word_found
    joined = perf_counter()
    # This is a superset of the previous radius-12 test.
    assert all(len(w)==13 for w in align.values())
    rotated = []
    for rot in rotations:
        ren = rename(rot, list(range(16)))
        row = []
        for c,v in bank.items():
            if len(v)>10:
                continue
            final = step(c+frames[0][24:],rot)[:24]
            row.append((final,tuple(ren[m] for m in v)))
        rotated.append(row)
    unions = {}
    for limit in (21,23):
        winners = {}
        for (f,p),u in align.items():
            for final,v in rotated[f]:
                if len(u)+len(v)>limit:
                    continue
                c = bytearray(24)
                for i,j in enumerate(p):
                    c[j]=final[i]
                c=bytes(c)
                if c not in corners:
                    continue
                w=u+v
                assert play(c+target[24:],w)==frames[f]
                if c not in winners or (len(w),w)<(len(winners[c][1]),winners[c][1]):
                    winners[c]=(f,w)
        unions[limit]=winners
    assert set(unions[21]) <= set(unions[23])
    rows=[]
    for c,(f,w) in sorted(unions[23].items()):
        assert check(c+target[24:],w,23)==frames[f]
        rows.append(c.hex()+'\t'+str(f)+'\t'+''.join(format(m,'x') for m in w)+'\n')
    out=HERE/'results/global-checker-body-corner-13-witnesses.tsv.gz'
    with gzip.GzipFile(filename=str(out),mode='wb',mtime=0) as z:
        z.write(''.join(rows).encode())
    result=dict(scope='B04 fixed body, all legal corners; all ≤13 body alignments '
                'then pinned corner-only bank. Other solutions are not included.',
        target_sha256=sha256(TARGET.read_bytes()).hexdigest(),bank_sha256=BANK_HASH,
        half_depth=6,bridge_turns=1,planted_controls=controls,
        planted_word_recovered=planted_word_found,shallow_cartesian_keys=shallow_keys,
        packed_transition_bit_controls=1920,native_join=proc.stderr.strip(),
        nonempty_bank_minimum=9,nonempty_bank_at_9=sum(len(w)==9 for w in bank.values()),
        alignment_pairs_by_length=dict(sorted(by_length.items())),
        distinct_goal_corner_actions=len(align),
        budgets={str(k):dict(covered=len(v),residual=11520-len(v),
            witnessed_costs=dict(sorted(Counter(len(w) for f,w in v.values()).items())),
            known_target_covered=target[:24] in v) for k,v in unions.items()},
        join_seconds=round(joined-start,3),total_seconds=round(perf_counter()-start,3),
        witness_sha256=sha256(out.read_bytes()).hexdigest())
    (HERE/'results/global-checker-body-corner-13.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
