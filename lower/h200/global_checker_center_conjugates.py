"""Count center-colour corrections from short conjugates of center-only actions."""
import argparse
from array import array
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import time

from family_wave_mixed_incidence_verify import AS,BS
from global_checker_center_kernel import unpack, word
from model import allow,corner_tree,identity,moves,play,require,solved,undo

HERE=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--dump",type=Path,help="optional native key/cost table, 9 bytes per row")
    a=ap.parse_args();require(not a.output.exists() and
                             (a.dump is None or not a.dump.exists()),"fresh output")
    start=time.perf_counter()
    corners=sorted(corner_tree());ci={v:i for i,v in enumerate(corners)}
    cm=array("H",(ci[bytes(c[m[i]] for i in range(24))] for c in corners for m in moves))
    parts=(tuple(range(24,36)),tuple(AS),tuple(BS))
    maps=[bytes(p.index(m[i]) for m in moves for i in p) for p in parts]
    labels=[sorted({solved[i] for i in p}) for p in (AS,BS)]
    codes=[sum(labels[j].index(solved[i])<<(2*k) for k,i in enumerate(p))
           for j,p in enumerate((AS,BS))]
    with tempfile.TemporaryDirectory(prefix="fto-center-conjugates-") as tmp:
        d=Path(tmp);join=d/"join";scan=d/"scan";data=d/"input";dump=d/"actions"
        for src,exe in [("global_checker_center_kernel.cpp",join),
                        ("global_checker_center_conjugates.cpp",scan)]:
            subprocess.run(["c++","-O3","-std=c++17",str(HERE/src),"-o",str(exe)],check=True)
        with data.open("wb") as f:
            cm.tofile(f)
            for p in maps:f.write(p)
            f.write(allow);f.write(ci[solved[:24]].to_bytes(4,"little"))
            for c in codes:
                # The join takes four-bit colors; this scanner takes two-bit colors.
                four=sum(((c>>(2*j))&3)<<(4*j) for j in range(12))
                f.write(four.to_bytes(8,"little"))
        with data.open("rb") as f:
            base=json.loads(subprocess.check_output([join,dump],stdin=f,text=True))
        seed_checks=0
        with dump.open("rb") as f:
            while row:=f.read(26):
                require(len(row)==26,"seed record")
                ca,cb,u,v,du,dv=struct.unpack("<QQIIBB",row)
                w=word(u,du)+undo(word(v,dv))
                s=play(identity,w)
                require(s[:36]==identity[:36] and len(w)<=12,"seed fixed sites")
                for part,code in ((AS,ca),(BS,cb)):
                    require(tuple(part.index(s[i]) for i in part)==unpack(code),
                            "seed permutation")
                seed_checks+=1
        inp=" ".join(map(str,codes))+"\n"+"\n".join(
            " ".join(str(p.index(m[i])) for p in (AS,BS) for i in p) for m in moves)+"\n"
        cmd=[scan,dump]+([a.dump.resolve()] if a.dump else [])
        result=json.loads(subprocess.check_output(cmd,input=inp,text=True))
    require(result["records"]==base["nonidentity_actions"]==seed_checks,"seed count")
    samples=result.pop("samples")
    for ca,cb,u,du,v,dv,g,gl,key in samples:
        w=word(g,gl)+word(u,du)+undo(word(v,dv))+undo(word(g,gl))
        s=play(solved,w)
        require(s[:36]==solved[:36],"fixed corners and edges")
        actual=0
        for j,p in enumerate((AS,BS)):
            for k,i in enumerate(p):actual|=labels[j].index(s[i])<<(2*(12*j+k))
        require(actual==key,"conjugate replay")
    result.update(seed_permutation_replays=seed_checks,physical_replay_controls=len(samples),seconds=round(time.perf_counter()-start,3),
        scope="Distinct center-color pairs from conjugating the selected <=12-turn "
              "center-only labelled actions by trace-normal paths of length <=2. "
              "All fix corners and edges pointwise; histogram costs are constructive.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
