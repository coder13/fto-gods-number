"""Audit the row-307 packed family against its physical witnesses."""
from pathlib import Path
import sys, re, json, hashlib
from collections import Counter
ROOT = Path(__file__).resolve().parents[2]
D = Path(__file__).with_name("trace307-audit")
sys.path[:0] = [str(ROOT/"upper/construct23/residual23"), str(ROOT/"lower/h200")]
from model import corner_tree, frames, play
from extend23 import check

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    meta = json.loads((D/"valid.json").read_text())
    lean = (D/"Family.lean").read_text()
    assert sha((D/"Family.lean").read_bytes()) == meta["lean"]
    assert sha((D/"full.txt").read_bytes()) == meta["sha256"]
    body = bytes.fromhex(meta["body"])
    assert len(body) == 36
    expected = bytes.fromhex((ROOT/"lower/h200/results/global-return-gaps.tsv").read_text().splitlines()[307].split()[0])
    assert body == expected
    packed_base = int(re.search(r"def base : State := readSite (0x[0-9a-f]+)",lean)[1],16).to_bytes(60,"little")
    assert packed_base[24:] == body
    goals = int(re.search(r"def goals : Nat := (0x[0-9a-f]+)",lean)[1],16).to_bytes(11520,"little")
    turntext = re.search(r"def turns : List Nat := \[(.*?)\]",lean,re.S)[1]
    turns = [int(h,16).to_bytes(11520,"little") for h in re.findall(r"0x[0-9a-f]+",turntext)]
    corners = sorted(corner_tree())
    # Check that the packed Lean corner table uses the same lane order.
    table = (ROOT/"lean/Fto/CornerRows.lean").read_text()
    cols = {int(i):int(h,16) for i,h in re.findall(r"\| (\d+) => (0x[0-9a-f]+)",table)}
    assert len(cols) == 24
    for p in range(24):
        assert cols[p].to_bytes(11520,"little") == bytes(c[p] for c in corners)
    lines = (D/"all.tsv").read_text().splitlines()
    assert lines[0] == "corner_rank\tgoal_frame\tmoves_to_goal\tsource"
    assert len(lines) == 11521 and len(turns) == 23
    raw = (D/"full.txt").read_text().splitlines()
    assert raw[0] == "FTO1 " + body.hex() and len(raw) == 11521
    hist = Counter()
    for i,line in enumerate(lines[1:]):
        k,g,w,_ = line.split()
        k,g = int(k),int(g)
        assert k == i and goals[i] == g and len(w) <= 23
        assert raw[i+1] == w
        word = [int(c,16) for c in w]
        assert [t[i] for t in turns] == word + [255]*(23-len(word))
        x = corners[i]+body
        assert play(x,word) == frames[g]
        if i % 181 == 0 or i == 11519:
            assert check(x,word) == frames[g]
        hist[len(word)] += 1
    report = dict(rows=11520, body=body.hex(), histogram=hist,
                  packed_columns_checked=24, native_replays=11520,
                  geometric_replays=len(range(0,11520,181))+1,
                  sha256={p.name:sha(p.read_bytes()) for p in (D/"Family.lean",D/"all.tsv",D/"full.txt",D/"valid.json")},
                  scope="All fixed-frame corners. Packed source agrees with every witness and corner lane. The large Lean theorem was not independently re-elaborated in this audit.")
    (D/"audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)

if __name__ == "__main__": main()
