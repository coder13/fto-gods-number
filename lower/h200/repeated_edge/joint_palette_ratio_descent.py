"""Build weighted tight and near-tight move masks for the 2A+B table."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import corner_tree, moves, require

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("bundle","ratio","mask","report"):
        p.add_argument(n,type=Path)
    a=p.parse_args()
    require(sys.byteorder=="little" and not a.mask.exists() and not a.report.exists(),"fresh outputs")
    manifest=json.loads((a.bundle/"manifest.json").read_text())
    files={n:(a.bundle/n).read_bytes() for n in manifest["sha256"]}
    require(all(sha256(b).hexdigest()==manifest["sha256"][n] for n,b in files.items()),"bundle")
    ratio=a.ratio.read_bytes()
    require(sha256(ratio).hexdigest()=="4be1ffdcbac5174c7decef245558c8b1b4443130ceabdb271f139918139f2676","ratio")
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    sites=manifest["sites"]
    with tempfile.TemporaryDirectory(prefix="fto-ratio-descent-") as tmp:
        d=Path(tmp)
        for n,b in files.items():(d/n).write_bytes(b)
        (d/"weighted-R").write_bytes(ratio)
        (d/"corner-moves-u16le.bin").write_bytes(b"".join(
            ci[bytes(c[m[j]] for j in range(24))].to_bytes(2,"little")
            for c in corners for m in moves))
        (d/"palette-moves-u8.bin").write_bytes(bytes(sites.index(m[j]) for m in moves for j in sites))
        exe=d/"build";out=d/"mask"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"joint_palette_ratio_descent.cpp"),
                        "-o",str(exe)],check=True)
        result=json.loads(subprocess.check_output([str(exe),str(d),str(out)],text=True))
        mask=out.read_bytes()
    result.update(format="weighted-tight-near-u32le-v1",mask_sha256=sha256(mask).hexdigest(),
                  ratio_sha256=sha256(ratio).hexdigest(),
                  bundle_manifest_sha256=sha256((a.bundle/"manifest.json").read_bytes()).hexdigest())
    a.mask.write_bytes(mask);a.report.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))

if __name__=="__main__":main()
