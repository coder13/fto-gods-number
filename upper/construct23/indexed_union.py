"""Reconcile the frozen indexed queue against named replayable inventories.

Counts indexed targets, not all legal positions. Symmetry matches retain the
transport index and source word so each match can be independently audited.
"""
from pathlib import Path
from collections import defaultdict, Counter
import json, hashlib, sys
ROOT = Path(__file__).resolve().parents[2]
WORK = Path("data/experiments")
sys.path[:0] = [str(ROOT/"upper/construct23/residual23"), str(ROOT/"lower/h200")]
from model import corner_tree, frames, play, moves, step
from finalize import canonical
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    qp = WORK/"month/live24.json"
    bp = ROOT/"lower/h200/results/global-return-gaps.tsv"
    q = json.loads(qp.read_text())["eligible"]
    bodies = [bytes.fromhex(l.split()[0]) for l in bp.read_text().splitlines()]
    corners = sorted(corner_tree())
    base = ROOT/"upper/construct23"
    paths = sorted(base.glob("*_hits.tsv")) + [base/n for n in
              ("wave_direct.tsv","wave_gaps.tsv","extend_gaps.tsv")]
    paths += [base/"body307-11424/total-11424.tsv",base/"body307-delta/delta.tsv"]
    jp = base/"join205-verified/join205.json"
    paths += [jp]
    inventory = defaultdict(list)
    def add(path, row, corner, word):
        assert 0 <= row < len(bodies) and 0 <= corner < len(corners)
        x = corners[corner]+bodies[row]
        inventory[x].append((str(path.relative_to(ROOT)),row,corner,word))
    for p in paths:
        if p == jp:
            for r in json.loads(p.read_text()):
                add(p,r["row"],r["corner"],r["word"])
        elif p.name in ("total-11424.tsv","delta.tsv"):
            for line in p.read_text().splitlines()[1:]:
                k,g,w = line.split()
                add(p,307,int(k),w)
        else:
            for line in p.read_text().splitlines():
                if line.strip():
                    r,k,w = line.split()[:3]
                    add(p,int(r),int(k),w)
    hits, missing = [], []
    inverse_moves = []
    for p,c in ACTIONS:
        ip = bytes(p.index(j) for j in range(60))
        forward = [moves.index(step(ip,step(m,p))) for m in moves]
        assert sorted(forward) == list(range(16))
        inverse_moves.append([forward.index(j) for j in range(16)])
    for i,r in enumerate(q):
        x = corners[r["corner"]]+bodies[r["row"]]
        assert sha(canonical(x)) == r["canonical_sha256"]
        found = None
        for ai,(p,c) in enumerate(ACTIONS):
            image = transform(x,p,c)
            for name,row,corner,word in inventory.get(image, ()):
                word_moves = [int(v,16) for v in word]
                assert len(word_moves) <= 23 and check(image,word_moves) == play(image,word_moves)
                assert play(image,word_moves) in frames
                transported = [inverse_moves[ai][m] for m in word_moves]
                end = play(x,transported)
                assert check(x,transported) == end and end in frames
                found = dict(index=i,row=r["row"],corner=r["corner"],action=ai,
                             source=name,source_row=row,source_corner=corner,word=word,
                             transported_word="".join(format(m,"x") for m in transported),
                             goal=frames.index(end))
                break
            if found: break
        if found: hits.append(found)
        else: missing.append(i)
    report = dict(indexed=len(q),covered=len(hits),remaining=len(missing),
                  hits=hits,missing=missing,
                  hashes={str(p):sha(p.read_bytes()) for p in [qp,bp,*paths]},
                  scope="Named explicit inventories and row-307 banks only; no global coverage or Lean claim. Action indices use neighbor_seeds.ACTIONS.")
    (a.out/"audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print("Indexed",len(q),"covered",len(hits),"remaining",len(missing))

if __name__ == "__main__":
    main()
