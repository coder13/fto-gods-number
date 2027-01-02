"""Enumerate all ≤9 visible-body corner corrections at the solved body.

This is the complete correction inventory needed by the B04 14+9 boundary.
It is not a search over direct solutions or over body alignments of length 14.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from model import corner_tree, frames, identity, moves, play, rotations, solved, step
from inverse_six_test import conjugate
from extend23 import check, undo

HERE=Path(__file__).resolve().parent


def main():
    start=perf_counter()
    corners=set(corner_tree())
    assert len(corners)==11520
    with tempfile.TemporaryDirectory(prefix='fto-all-nine-') as td:
        exe=Path(td)/'join'
        subprocess.run(['c++','-O3','-std=c++17',
            str(HERE/'global_checker_all_nine_corrections.cpp'),'-o',str(exe)],
            check=True,timeout=30)
        data=b''.join([*moves,solved,*frames])
        out=subprocess.run([exe],input=data,capture_output=True,check=True,timeout=40)
    rows=[]
    for line in out.stdout.decode().splitlines():
        f,cost,c,w=line.split()
        f,cost,c=int(f),int(cost),bytes.fromhex(c)
        w=tuple(int(m,16) for m in w) if w!='-' else ()
        assert c in corners and len(w)==cost<=9 and play(c+solved[24:],w)==frames[f]
        rows.append((f,c,w))
    assert len({(f,c) for f,c,w in rows})==len(rows)
    # Independently replay every result in the geometric model.
    for f,c,w in rows:assert check(c+solved[24:],w,9)==frames[f]
    # A correction starting at any goal body transports to the solved body.
    # Check the full permutation identity and the corner domain explicitly.
    for f,rot in enumerate(rotations):
        ren=conjugate(rot)
        assert {step(g,rot) for g in frames}==set(frames)
        assert all(step(moves[m],rot)==step(rot,moves[ren[m]]) for m in range(16))
        assert step(solved,rot)==frames[f]
        assert {step(c+solved[24:],rot)[:24] for c in corners}==corners
    by_frame={str(f):dict(states=sum(g==f for g,c,w in rows),
             costs=dict(sorted(Counter(len(w) for g,c,w in rows if g==f).items())))
             for f in range(12)}
    lines=''.join(f'{f}\t{len(w)}\t{c.hex()}\t'+(''.join(format(m,'x') for m in w) or '-')+'\n'
                  for f,c,w in sorted(rows))
    dest=HERE/'results/global-checker-all-nine-corrections.tsv'
    dest.write_text(lines)
    bank=json.loads(__import__('gzip').decompress(
        (HERE/'results/global-checker-corner-lift-bank-v1.json.gz').read_bytes()))['solutions']
    bank9={bytes.fromhex(c) for c,w in bank.items() if len(w)<=9}
    frame0={c for f,c,w in rows if f==0}
    report=dict(scope='All physical ≤9-turn solutions from the solved visible body '
        'to any goal, with arbitrary legal corners. Not labelled-site stabilizers.',
        native=out.stderr.decode().splitlines(),by_goal=by_frame,
        distinct_frame0_corners=len(frame0),pinned_bank_at_most_9=len(bank9),
        frame0_outside_pinned_bank=len(frame0-bank9),
        pinned_bank_missing_at_frame0=len(bank9-frame0),
        rotation_transport_controls=12*16,corner_domain_transport_checks=12*len(corners),
        witness_sha256=sha256(dest.read_bytes()).hexdigest(),
        seconds=round(perf_counter()-start,3),dual_replayed=len(rows))
    (HERE/'results/global-checker-all-nine-corrections.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
