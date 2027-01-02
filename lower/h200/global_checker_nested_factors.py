"""Build independent center and corner factors for nested projections."""
import argparse
from array import array
from collections import Counter
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from hashlib import sha256

from family_wave_mixed_incidence_verify import AS,BS
from global_checker_center_kernel import unpack,word
from model import allow,corner_tree,identity,moves,play,require,solved,undo

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--projection",choices=("A","AB"),default="AB")
    a=p.parse_args()
    require(sys.byteorder=="little" and not a.output.exists(),"fresh output")
    corners=sorted(corner_tree()); ci={v:i for i,v in enumerate(corners)}
    cm=array("H",(ci[bytes(c[m[i]] for i in range(24))] for c in corners for m in moves))
    parts=(tuple(range(24,36)),tuple(AS),tuple(BS))
    maps=[bytes(part.index(m[i]) for m in moves for i in part) for part in parts]
    codes=[]
    for part in (AS,BS):
        colours=sorted({solved[i] for i in part})
        codes.append(sum(colours.index(solved[i])<<(4*j) for j,i in enumerate(part)))
    with tempfile.TemporaryDirectory(prefix="fto-nested-factors-") as tmp:
        d=Path(tmp);exe=d/"join";data=d/"input";dump=d/"actions"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_center_kernel.cpp"),
                        "-o",str(exe)],check=True)
        with data.open("wb") as f:
            cm.tofile(f)
            for m in maps:f.write(m)
            f.write(allow);f.write(ci[solved[:24]].to_bytes(4,"little"))
            for c in codes:f.write(c.to_bytes(8,"little"))
        with data.open("rb") as f:
            summary=json.loads(subprocess.check_output([exe,dump],stdin=f,text=True))
        # Keep the cheapest witness for each selected center projection.
        # Edges and corners are fixed by every input action.
        sites=tuple(AS) if a.projection=="A" else tuple(AS)+tuple(BS)
        bank={bytes(solved[i] for i in sites):()}
        total=0
        with dump.open("rb") as f:
            while row:=f.read(26):
                require(len(row)==26,"record")
                ca,cb,u,v,du,dv=struct.unpack("<QQIIBB",row);total+=1
                w=tuple(word(u,du)+[m^8 for m in reversed(word(v,dv))])
                key=bytes(solved[AS[j]] for j in unpack(ca))
                if a.projection=="AB":key+=bytes(solved[BS[j]] for j in unpack(cb))
                old=bank.get(key)
                if old is None or (len(w),w)<(len(old),old):bank[key]=w
        require(total==summary["nonidentity_actions"],"action count")
    for key,w in bank.items():
        s=play(solved,w)
        require(s[:36]==solved[:36] and bytes(s[i] for i in sites)==key and len(w)<=12,
                "center witness")
    atoms_path=ROOT/"upper/construct23/corner-loops/loops.tsv"
    atoms=[tuple(int(c,16) for c in line) for line in atoms_path.read_text().splitlines()]
    kbank={}
    for w in [()]+atoms+[u+v for u in atoms for v in atoms]:
        s=play(solved,w)
        require(s[24:]==solved[24:] and len(w)<=18,"corner witness")
        if s not in kbank or (len(w),w)<(len(kbank[s]),kbank[s]):kbank[s]=w
    require(len(kbank)==225,"corner bank")
    result=dict(center_actions=total,projection=a.projection,
        center=[dict(state=k.hex(),scramble="".join(format(m,"x") for m in w))
                  for k,w in sorted(bank.items())],
        corner=[dict(state=k.hex(),scramble="".join(format(m,"x") for m in w))
                for k,w in sorted(kbank.items())],
        center_hist=dict(sorted(Counter(map(len,bank.values())).items())),
        corner_hist=dict(sorted(Counter(map(len,kbank.values())).items())),
        scope="Center words fix all labelled corners and edges. Corner words fix all "
              "noncorner colors. Center bank separates the selected palettes.")
    a.output.write_text(json.dumps(result,separators=(",",":"))+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("center","corner")},indent=2))
    print("bank sizes",len(bank),len(kbank))

if __name__=="__main__":main()
