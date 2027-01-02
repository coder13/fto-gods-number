"""Replay a frozen row-307 bank delta against the prior frozen bank."""
from pathlib import Path
import hashlib
import json
import sys
from collections import Counter
ROOT = Path(__file__).resolve().parents[2]
D = Path(__file__).with_name("body307-delta")
sys.path[:0] = [str(ROOT/"upper/construct23/residual23"), str(ROOT/"lower/h200")]
from model import corner_tree, frames, play, undo
from extend23 import check

def sha(b):
    return hashlib.sha256(b).hexdigest()

def read(s):
    lines = s.splitlines()
    assert lines[0] == "corner_rank\tgoal_frame\tmoves_to_goal"
    result = {}
    for line in lines[1:]:
        k,g,w = line.split("\t")
        k,g = int(k),int(g)
        assert 0 <= k < 11520 and k not in result and 0 <= g < 12
        result[k] = (g,w)
    return result

def serialize(rows):
    return ("corner_rank\tgoal_frame\tmoves_to_goal\n" +
            "".join(f"{k}\t{g}\t{w}\n" for k,(g,w) in sorted(rows.items()))).encode()

def main():
    prior = ROOT/"upper/construct23/body307-11424/total-11424.tsv"
    old = read(prior.read_text())
    delta = read((D/"delta.tsv").read_text())
    assert not old.keys() & delta.keys()
    union = old | delta
    m = json.loads((D/"manifest.json").read_text())
    assert sha(prior.read_bytes()) == m["prior_sha256"]
    assert sha((D/"delta.tsv").read_bytes()) == m["delta_sha256"]
    assert sha(serialize(union)) == m["reconstructed_sha256"]
    corners = sorted(corner_tree())
    body = bytes.fromhex((ROOT/"lower/h200/results/global-return-gaps.tsv").read_text().splitlines()[307].split()[0])
    indexed = {r["index"]:r for r in json.loads((ROOT/"upper/construct23/index307-audit/receipts.json").read_text())}
    receipts = []
    for k,(g,w) in sorted(delta.items()):
        x = corners[k]+body
        moves = [int(v,16) for v in w]
        assert len(moves) <= 23 and check(x,moves) == play(x,moves) == frames[g]
        assert play(frames[g],undo(moves)) == x
        already = k in indexed
        if already:
            assert indexed[k]["state"] == x.hex()
        receipts.append(dict(index=k,row=307,corner=k,state=x.hex(),word=w,
                             length=len(w),goal=g,previous_indexed=already))
    (D/"receipts.json").write_text(json.dumps(receipts,indent=2)+"\n")
    report = dict(prior=len(old),delta=len(delta),bank=len(union),
                  previous_indexed_overlap=sum(r["previous_indexed"] for r in receipts),
                  length_histogram=Counter(r["length"] for r in receipts),
                  remaining_bank=11520-len(union),
                  scope="Fixed row 307 only. Prior bank replay recorded in body307-11424/audit.json. No global novelty or full-body Lean theorem.")
    (D/"audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)

if __name__ == "__main__":
    main()
