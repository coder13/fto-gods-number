"""Enumerate edge actions preserving visible corners and centers with a 6+6 join."""
import argparse
from array import array
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_center_kernel import word
from model import allow, corner_tree, identity, moves, play, require, solved

HERE=Path(__file__).resolve().parent


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--face-only",action="store_true")
    ap.add_argument("--bank-output",type=Path,help="write compact Lean witness input")
    a=ap.parse_args()
    require(sys.byteorder=="little" and not a.output.exists(),"fresh output")
    require(a.bank_output is None or not a.bank_output.exists(),"fresh bank")
    start=time.perf_counter()
    corners=sorted(corner_tree()); ci={v:i for i,v in enumerate(corners)}
    cm=array("H",(ci[bytes(c[m[i]] for i in range(24))] for c in corners for m in moves))
    parts=(tuple(range(24,36)),tuple(AS),tuple(BS))
    require(all({m[i] for i in p}==set(p) for m in moves for p in parts),"invariant")
    maps=[bytes(p.index(m[i]) for m in moves for i in p) for p in parts]
    codes=[]
    for p in (AS,BS):
        colours=sorted({solved[i] for i in p})
        require(len(colours)==4,"palette")
        codes.append(sum(colours.index(solved[i])<<(2*j) for j,i in enumerate(p)))
    with tempfile.TemporaryDirectory(prefix="fto-edge-cycles-") as tmp:
        d=Path(tmp); exe=d/"join"; data=d/"input"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_edge_kernel.cpp"),
                        "-o",str(exe)],check=True)
        with data.open("wb") as f:
            cm.tofile(f)
            for m in maps:f.write(m)
            f.write(bytes(int(i%8!=j%8) for i in range(16) for j in range(16)) if a.face_only else allow)
            f.write(ci[solved[:24]].to_bytes(4,"little"))
            for c in codes:f.write(c.to_bytes(8,"little"))
        with data.open("rb") as f:
            result=json.loads(subprocess.check_output([exe],stdin=f,text=True))
    # Each edge site is a distinct visible piece in the solved reference.
    require(len(set(solved[24:36]))==12,"edge colours distinct")
    entries=[]
    for e,u,du,v,dv in result.pop("cycles"):
        w=word(u,du)+[m^8 for m in reversed(word(v,dv))]
        s=play(solved,w)
        require(s[:24]==solved[:24] and all(s[i]==solved[i] for i in (*AS,*BS)),
                "fixed visible corners and centres")
        perm=[(e>>(4*i))&15 for i in range(12)]
        require(sorted(perm)==list(range(12)),
                "permutation")
        require(s[24:36]==bytes(solved[24+j] for j in perm),"edge action")
        entries.append(dict(permutation=perm,scramble="".join(format(m,"x") for m in w)))
    entries.sort(key=lambda x:x["permutation"])
    require(len({tuple(e["permutation"]) for e in entries})==len(entries),"unique")
    require(dict(Counter(len(e["scramble"]) for e in entries))==
            {i:n for i,n in enumerate(result["hist"]) if n},"histogram")
    if a.bank_output is not None:
        bank=[dict(edges=[24+i for i in r["permutation"]],scramble=r["scramble"]) for r in entries]
        a.bank_output.write_text(json.dumps(bank,separators=(",",":"))+"\n")
    result.update(cycles=entries,grammar="same-face-only" if a.face_only else "trace-normal",
                  seconds=round(time.perf_counter()-start,3),
                  scope="Visible edge actions from <=12 turns, fixing all "
                        "corner and center colors. Center sites need not be fixed "
                        "pointwise. No unrestricted diameter claim.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="cycles"},indent=2))
    print("verified actions",len(entries))


if __name__=="__main__":
    main()
