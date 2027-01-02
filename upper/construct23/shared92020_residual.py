"""Extract and audit the eight frozen shared180 bodies, without searching.

The input contains full physical words. Native masks without words are not
accepted as certificates by this script.
"""
from pathlib import Path
from collections import Counter
import argparse, gzip, hashlib, json, sys
ROOT = Path(__file__).resolve().parents[2]
BASE = Path("data/experiments/month/shared180")
OUT = Path(__file__).with_name("shared92020-audit")
sys.path[:0] = [str(ROOT/"upper/construct23/residual23"),str(ROOT/"lower/h200")]
from model import corner_tree, frames, play, undo
from extend23 import check

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("words",type=Path,help="Frozen t,corner,goal,word,source TSV")
    p.add_argument("--benchmark",type=Path,default=ROOT/"upper/construct23/closure180-audit/benchmark.json")
    p.add_argument("--out",type=Path,default=OUT)
    a = p.parse_args()
    assert sha(a.benchmark.read_bytes()) == "d6ce308a992d186e42bc0160421d86bff47e99d9c1415ec8bce9da2dff261466"
    doc = json.loads(a.benchmark.read_text())
    bodies = [bytes.fromhex(b) for group in ("closure","ordinary") for b in doc["groups"][group]]
    assert len(set(bodies)) == len(bodies) == 8
    assert all(len(b)==36 for b in bodies)
    corners = sorted(corner_tree())
    assert len(corners) == 11520
    words = {}
    assert sha(gzip.decompress(a.words.read_bytes()) if a.words.suffix == ".gz" else a.words.read_bytes()) == "24f9718c2e58044b4be5de03159e270590c42a8a5984e337c0fd58fa37b2fb55"
    data = gzip.decompress(a.words.read_bytes()) if a.words.suffix == ".gz" else a.words.read_bytes()
    for line in data.decode().splitlines():
        t,k,g,w,source = line.split()
        t,k,g = int(t),int(k),int(g)
        assert 0 <= t < 8 and 0 <= k < 11520 and 0 <= g < 12 and (t,k) not in words
        x = corners[k]+bodies[t]
        ms = [int(c,16) for c in w]
        assert len(ms) <= 23 and play(x,ms) == frames[g]
        assert play(frames[g],undo(ms)) == x
        if k % 251 == 0:
            assert check(x,ms) == frames[g]
        words[t,k] = (g,w,source)
    a.out.mkdir(parents=True,exist_ok=True)
    raw = "".join(f"{t}\t{k}\t{g}\t{w}\t{s}\n" for (t,k),(g,w,s) in sorted(words.items())).encode()
    (a.out/"words.tsv.gz").write_bytes(gzip.compress(raw,mtime=0))
    report = []
    for t,b in enumerate(bodies):
        covered = {k for u,k in words if u == t}
        missing = sorted(set(range(11520))-covered)
        mask = sum(1 << k for k in covered)
        report.append(dict(task=t,body=b.hex(),covered=len(covered),missing=missing,
                           mask_hex=hex(mask),histogram=Counter(len(w) for (u,_),(_,w,_) in words.items() if u==t)))
    result = dict(benchmark_sha256=sha(a.benchmark.read_bytes()),input_sha256=sha(data),
                  words_sha256=sha(raw),bodies=report,
                  scope="Eight predeclared bodies, fixed physical frame. Only replayed words count. No Lean soundness of native masks assumed.")
    (a.out/"audit.json").write_text(json.dumps(result,indent=2)+"\n")
    print("coverage", [r["covered"] for r in report], "residual", [len(r["missing"]) for r in report])

if __name__ == "__main__": main()
