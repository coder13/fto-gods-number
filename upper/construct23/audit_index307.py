"""Verify the 115 originally indexed row-307 gaps and link their sources."""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
D = Path(__file__).with_name("index307-audit")
sys.path[:0] = [str(ROOT/"upper/construct23/residual23"), str(ROOT/"lower/h200")]
from model import corner_tree, frames, play, undo
from extend23 import check

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    rows_path = ROOT/"lower/h200/results/global-return-gaps.tsv"
    row = rows_path.read_text().splitlines()[307].split()
    body = bytes.fromhex(row[0])
    corners = sorted(corner_tree())
    gaps = set(map(int, row[3:]))
    assert len(gaps) == 115 and len(corners) == 11520
    bank_path = ROOT/"upper/construct23/body307-11424/total-11424.tsv"
    bank = {}
    for l in bank_path.read_text().splitlines()[1:]:
        k,g,w = l.split()
        assert int(k) not in bank
        bank[int(k)] = (int(g),w)
    named = defaultdict(list)
    base = ROOT/"upper/construct23"
    files = sorted(base.glob("*_hits.tsv")) + [base/n for n in
             ("wave_direct.tsv", "wave_gaps.tsv", "extend_gaps.tsv")]
    for f in files:
        for l in f.read_text().splitlines():
            if not l.strip(): continue
            r,k,w = l.split()[:3]
            if int(r) == 307 and int(k) in gaps:
                named[int(k)].append((f.name,w))
    receipts, counts = [], Counter()
    for l in (D/"finalindex307.tsv").read_text().splitlines()[1:]:
        k,w,source = l.split()
        k = int(k)
        assert k in gaps and k not in {r["index"] for r in receipts}
        state = corners[k]+body
        moves = [int(v,16) for v in w]
        assert len(moves) <= 23
        goal = check(state,moves)
        assert play(state,moves) == goal and play(goal,undo(moves)) == state
        if source == "join":
            assert k in bank and bank[k] == (frames.index(goal),w)
        elif source == "archive":
            assert any(v == w for _,v in named[k])
        else:
            raise ValueError(source)
        counts[source] += 1
        receipts.append(dict(index=k,row=307,corner=k,state=state.hex(),word=w,
                             length=len(w),goal=frames.index(goal),source=source))
    assert {r["index"] for r in receipts} == gaps
    (D/"receipts.json").write_text(json.dumps(receipts,indent=2)+"\n")
    report = dict(input_sha256=sha(D/"finalindex307.tsv"),bank_sha256=sha(bank_path),
                  index_sha256=sha(rows_path),indexed_gaps=len(gaps),verified=len(receipts),
                  source_counts=counts,
                  length_histogram=Counter(r["length"] for r in receipts),
                  archive_sources={r["index"]:[f for f,w in named[r["index"]] if w == r["word"]]
                                   for r in receipts if r["source"] == "archive"},
                  scope="Original indexed row 307 gaps only. All 115 dual replayed. "
                        "Other corners in the fixed body are outside this certificate.")
    (D/"audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)

if __name__ == "__main__":
    main()
