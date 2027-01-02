"""Audit short scrambles fixing all labelled corner and edge sites."""
import argparse
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import struct
import sys
import tempfile
import time

from family_wave_mixed_incidence_verify import AS, BS
from model import allow, corner_tree, identity, moves, play, require, solved

HERE = Path(__file__).resolve().parent


def unpack(x):
    return tuple((x >> (4*i)) & 15 for i in range(12))


def word(x, n):
    return [int((x >> (4*i)) & 15) for i in range(n)]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--audit-actions",action="store_true",
                   help="replay every exported action in the independent Python model")
    p.add_argument("--face-only",action="store_true",
                   help="independent broader half-word grammar without commuting-face ordering")
    a=p.parse_args()
    require(sys.byteorder=="little" and not a.output.exists(),"fresh little-endian output")
    start=time.perf_counter()
    corners=sorted(corner_tree()); ci={v:i for i,v in enumerate(corners)}
    cm=array("H",(ci[bytes(c[m[i]] for i in range(24))] for c in corners for m in moves))
    parts=(tuple(range(24,36)),tuple(AS),tuple(BS))
    require(sorted(i for part in (tuple(range(24)),*parts) for i in part)==list(range(60)),
            "partition")
    require(all({m[i] for i in part}==set(part) for m in moves for part in parts),
            "invariant sites")
    maps=[bytes(part.index(m[i]) for m in moves for i in part) for part in parts]
    with tempfile.TemporaryDirectory(prefix="fto-center-kernel-") as tmp:
        d=Path(tmp);exe=d/"enumerate";data=d/"input"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_center_kernel.cpp"),
                        "-o",str(exe)],check=True)
        with data.open("wb") as f:
            cm.tofile(f)
            for b in maps:f.write(b)
            grammar=bytes(int(i%8!=j%8) for i in range(16) for j in range(16)) if a.face_only else allow
            f.write(grammar);f.write(ci[solved[:24]].to_bytes(4,"little"))
            for part in (AS,BS):
                colours=sorted({solved[i] for i in part})
                code=sum(colours.index(solved[i]) << (4*j) for j,i in enumerate(part))
                f.write(code.to_bytes(8,"little"))
        dump=d/"actions.bin"
        with data.open("rb") as f:
            result=json.loads(subprocess.check_output([exe,dump] if a.audit_actions else [exe],
                                                      stdin=f,text=True))
        if a.audit_actions:
            actions=set()
            # Color keys use the two invariant site lists, not contiguous layout.
            colours={tuple(bytes(solved[i] for i in sites) for sites in (AS,BS)):0}
            counts=Counter()
            with dump.open("rb") as f:
                while row:=f.read(26):
                    require(len(row)==26,"action record")
                    ca,cb,u,v,du,dv=struct.unpack("<QQIIBB",row)
                    w=word(u,du)+[m^8 for m in reversed(word(v,dv))]
                    state=play(identity,w)
                    require(state[:36]==identity[:36],"fixed sites")
                    for sites,code in ((AS,ca),(BS,cb)):
                        require(tuple(sites.index(state[i]) for i in sites)==unpack(code),
                                "action replay")
                    require((ca,cb) not in actions,"duplicate action")
                    actions.add((ca,cb));counts[du+dv]+=1
                    key=tuple(bytes(solved[state[i]] for i in sites) for sites in (AS,BS))
                    colours[key]=min(colours.get(key,99),du+dv)
            require(len(actions)==result["nonidentity_actions"] and
                    [counts[i] for i in range(13)]==result["by_min_length"],"action counts")
            cc=Counter(colours.values())
            require(len(colours)==result["distinct_solved_colours"] and
                    [cc[i] for i in range(13)]==result["colour_by_min_length"],"colour counts")
            result["independent_action_replays"]=len(actions)
    for ca,cb,u,du,v,dv in result["samples"] + result["pure_three"]:
        w=word(u,du)+[m^8 for m in reversed(word(v,dv))]
        action=play(identity,w)
        require(action[:36]==identity[:36],"fixed corner and edge sites")
        for sites,code in ((AS,ca),(BS,cb)):
            require(tuple(sites.index(action[i]) for i in sites)==unpack(code),
                    "centre action replay")
    h=result["by_min_length"]
    require(not any(h[:10]),"minimum loop cost")
    cap=1+sum(h)+sum(h[i]*h[j] for i in range(10,13) for j in range(10,13) if i+j<=23)
    result.update(two_loop_capacity_upper=cap,center_colour_domain=369600**2,
                  grammar="same-face-only" if a.face_only else "trace-normal",
                  seconds=round(time.perf_counter()-start,3),
                  scope="All labelled center-site actions of scrambles of length <=12 "
                        "fixing corner and edge sites pointwise, under faithful corner projection. "
                        "Length is the minimum over enumerated 6+6 splits. "
                        "No full-state coverage or 24-turn exclusion.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("samples","pure_three")},indent=2))


if __name__=="__main__":
    main()
