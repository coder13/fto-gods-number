"""Build and validate canonical descent masks for the joint palette table."""
import argparse
from array import array
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from family_wave_mixed_incidence_verify import AS
from model import corner_tree, group_actions, moves, require, solved, step


def sha(b):return sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path);p.add_argument("mask",type=Path);p.add_argument("report",type=Path)
    a=p.parse_args()
    require(sys.byteorder=="little" and not a.mask.exists() and not a.report.exists(),"fresh little-endian output")
    m=json.loads((a.bundle/"manifest.json").read_text())
    files={n:(a.bundle/n).read_bytes() for n in m["sha256"]}
    require(m["format"]=="corner-palette-v1" and all(sha(v)==m["sha256"][k] for k,v in files.items()),"bundle")
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    require(files["corners.bin"]==b"".join(corners),"corners")
    colours=m["colours"]
    syms=[(p,c+bytes(196)) for p,c in group_actions()
          if {p[i] for i in AS}==set(AS) and {c[i] for i in colours}==set(colours)]
    require(len(syms)==288 and tuple(m["sites"])==tuple(AS),"symmetry")
    cm=array("H",(ci[bytes(c[mv[i]] for i in range(24))] for c in corners for mv in moves))
    gm=[]
    for p,c in syms:
        ip=bytes(p.index(i) for i in range(60))
        gm.append([moves.index(step(ip,step(mv,p))) for mv in moves])
        require(all(gm[-1][i^8]==(gm[-1][i]^8) for i in range(16)),"inverse conjugation")
    mp=bytes(AS.index(mv[i]) for mv in moves for i in AS)
    with tempfile.TemporaryDirectory(prefix="fto-joint-descent-") as tmp:
        d=Path(tmp)
        for n,b in files.items():(d/n).write_bytes(b)
        (d/"corner-moves-u16le.bin").write_bytes(cm.tobytes())
        (d/"palette-moves-u8.bin").write_bytes(mp)
        exe=d/"build";mask=d/"mask"
        subprocess.run(["c++","-O3","-std=c++17",str(Path(__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
        result=json.loads(subprocess.check_output([str(exe),str(d),str(mask)],text=True))
        data=mask.read_bytes()
    require(len(data)==len(files["distance-u8.bin"])*4,"mask size")
    # Store the checked conjugation separately in the report for reproducibility.
    result.update(format="canonical-descents-nonascending-u32le-v2",mask_sha256=sha(data),
                  bundle_manifest_sha256=sha((a.bundle/"manifest.json").read_bytes()),
                  symmetry_move_images=gm,scope="Canonical projected descent masks only; full-state linkage is separate.")
    a.mask.write_bytes(data);a.report.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="symmetry_move_images"},indent=2))


if __name__=="__main__":main()
