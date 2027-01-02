"""Export exact full-state obligations and audit their legal reachability.

Corner-only tree edges fix all noncorner sites. Transfer from one replayed
state per body proves reachability of the missing joins in the native model.
The resulting paths are legality witnesses, not ≤23 solutions.
"""
from pathlib import Path
from functools import lru_cache
import hashlib, sys, json
from emit_shared92020 import load, D
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"lower/h200"))
from model import corner_tree, frames, play, undo

def main():
    data,bodies,words=load()
    tree=corner_tree()
    corners=sorted(tree)
    @lru_cache(None)
    def path(c):
        edge=tree[c]
        if edge is None: return ()
        prev,w=edge
        return path(prev)+tuple(w)
    lines=["task\trank\tstate_hex\tsha256"]
    for r in data["bodies"]:
        t=r["task"]
        ref=min(k for u,k in words if u==t)
        g,w=words[t,ref]
        x=corners[ref]+bytes.fromhex(bodies[t])
        assert play(frames[g],undo(w))==x
        for k in r["missing"]:
            target=corners[k]+bytes.fromhex(bodies[t])
            transfer=undo(path(corners[ref]))+list(path(corners[k]))
            assert play(x,transfer)==target
            lines.append(f"{t}\t{k}\t{target.hex()}\t{hashlib.sha256(target).hexdigest()}")
    assert len(lines)==141
    raw=("\n".join(lines)+"\n").encode()
    (D/"holes.tsv").write_bytes(raw)
    print("140 reachable full states; SHA256",hashlib.sha256(raw).hexdigest())
if __name__=="__main__": main()
