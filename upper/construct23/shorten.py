"""Test universal shortening on complete, previously verified 23-turn ledgers."""
import csv
import gzip
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'lower/h200'))
from model import moves, identity, step, play, solved, frames, group_actions

HERE = Path(__file__).resolve().parent
RULES = ROOT/'upper/fmc31/results/repairs.tsv'
LEDGERS = ROOT/'lower/h200/results/neighbors-20261231'


def rules():
    out = {}
    with RULES.open() as f:
        for row in csv.DictReader(f, delimiter='\t'):
            if row['universal'] != '1':
                continue
            u, v = (tuple(int(c,16) for c in row[k]) for k in ('before','after'))
            assert len(v)<len(u)
            assert play(identity,u)==play(identity,v)
            out[u]=v
    # Conjugate each universal rule by every goal-preserving symmetry.
    for p, c in group_actions():
        inv = bytes(p.index(i) for i in identity)
        rename = [moves.index(step(inv, step(m, p))) for m in moves]
        for u,v in list(out.items()):
            a,b = tuple(rename[m] for m in u), tuple(rename[m] for m in v)
            assert play(identity,a)==play(identity,b)
            if a not in out or (len(b),b)<(len(out[a]),out[a]):
                out[a]=b
    return out


def reduce_word(w, table):
    w=tuple(w)
    while True:
        found=False
        for i in range(len(w)):
            for n in (8,7):
                u=w[i:i+n]
                if len(u)==n and u in table:
                    w=w[:i]+table[u]+w[i+n:]
                    found=True
                    break
            if found:
                break
        if not found:
            return w


def main():
    table=rules()
    counts=Counter()
    for path in sorted(LEDGERS.glob('*.txt.gz')):
        local=Counter()
        with gzip.open(path,'rt') as f:
            tag, body=f.readline().split()
            assert tag=='FTO1'
            body=bytes.fromhex(body)
            # Ledger order is the sorted corner orbit.
            from model import corner_tree
            corners=sorted(corner_tree())
            words=f.read().splitlines()
            assert len(words)==len(corners)
            for corner,line in zip(corners,words):
                w=tuple(int(c,16) for c in line.strip())
                assert len(w)<=23 and play(corner+body,w) in frames
                v=reduce_word(w,table)
                assert play(corner+body,v) in frames
                local[len(w),len(v)]+=1
        counts.update(local)
        print(path.name,sorted(local.items()),flush=True)
    print('total',sorted(counts.items()),'rules',len(table))


if __name__=='__main__':
    main()
