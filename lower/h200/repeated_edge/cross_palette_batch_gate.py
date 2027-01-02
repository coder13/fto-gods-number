"""Compare full-state and factored joint gates on shared target prefixes."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import sys
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import allow, corner_tree, group_actions, moves, play, require
from global_checker_palette_masks import REGION


def sha(b):
    return sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path);p.add_argument("cross",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--region",type=Path,default=REGION)
    p.add_argument("--bodies",type=int,default=32)
    p.add_argument("--prefixes",type=int,default=16)
    p.add_argument("--offset",type=int,default=0)
    p.add_argument("--seed",type=int,default=20270101)
    a=p.parse_args()
    if a.output.exists() or not 1<=a.bodies<=128 or not 2<=a.prefixes<=32 or not 0<=a.offset<8192//a.bodies:
        p.error("fresh output and bounded panel sizes required")
    start=time.perf_counter()
    cm=json.loads((a.cross/"manifest.json").read_text())
    require(cm["format"]=="cross-palette-v1" and
            sha((a.cross/"routes").read_bytes())=="b56908c337f462c211ce09d63aab7ed7a4b4c04575c5a73a6530cb5a5ca547cd" and
            sha((a.cross/"sites").read_bytes())=="d998c355375502ee7137b8677fbcea6ec458554463db9a4070ef208c4e7aab36","cross inputs")
    require(all(sha((a.cross/str(i)/"distance").read_bytes())==t["sha256"]
                for i,t in enumerate(cm["tables"])),"cross distances")
    m=json.loads((a.bundle/"manifest.json").read_text())
    require(m["format"]=="corner-palette-v1","bundle format")
    files={n:(a.bundle/n).read_bytes() for n in m["sha256"]}
    require(all(sha(b)==m["sha256"][n] for n,b in files.items()),"bundle hashes")
    rm=json.loads((a.region/"manifest.json").read_text())
    raw=(a.region/"bodies.tsv").read_bytes()
    require(sha(raw)==rm["sha256"]["bodies.tsv"],"region hash")
    bodies=[]
    for line in raw.decode().splitlines():
        i,b=line.split();v=bytes.fromhex(b)
        require(int(i)==len(bodies) and len(v)==36,"body")
        bodies.append(v)
    require(len(bodies)==8192,"region dimensions")
    ids=[a.offset+i*len(bodies)//a.bodies for i in range(a.bodies)]
    corners=sorted(corner_tree())
    require(files["corners.bin"]==b"".join(corners),"corner order")
    rng=Random(a.seed);words=[]
    for i in range(a.prefixes):
        word=[]
        for _ in range(14+i%2):
            word.append(rng.choice([m for m in range(16) if not word or allow[16*word[-1]+m]]))
        words.append(word)
    def padded(w):return bytes(w)+bytes([255])*(16-len(w))
    controls=bytearray()
    for _ in range(128):
        s=rng.choice(corners)+bodies[rng.choice(ids)]
        w=rng.choice(words)
        controls.extend(s+play(s,w)+padded(w))
    prepared=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="fto-joint-batch-") as tmp:
        d=Path(tmp)
        def put(n,b):(d/n).write_bytes(b)
        put("moves",b"".join(moves));put("syms",b"".join(p+c for p,c in group_actions()[::36]))
        put("corners",b"".join(corners))
        put("sites",bytes(m["sites"])*2)
        put("colours",bytes(255 for _ in range(60)))
        put("allow",allow);put("starts",b"");put("joint-controls",b"")
        put("bodies",b"".join(bodies[i] for i in ids))
        put("prefixes",b"".join(map(padded,words)));put("batch-controls",controls)
        for n,src in [("joint-cs","corner-sym-u16le.bin"),("joint-side","side-corner-u16le.bin"),
                      ("joint-dist","distance-u8.bin"),("joint-sp","palette-site-u8.bin"),
                      ("joint-sc","palette-colour-u8.bin"),("joint-action","side-action-u8.bin")]:
            put(n,files[src])
        put("joint-sites",bytes(m["sites"]))
        cols=m["colours"]
        put("joint-colours",bytes(cols.index(i) if i in cols else 255 for i in range(60)))
        exe=d/"bench"
        subprocess.run(["c++","-O3","-std=c++17",str(Path(__file__).with_name("cross_palette_batch_gate.cpp")),"-o",str(exe)],check=True)
        setup=time.perf_counter()
        result=json.loads(subprocess.check_output([str(exe),str(d),str(a.cross.resolve())],text=True))
    end=time.perf_counter()
    require(len({r["passes"] for r in result["runs"]})==1,"mass")
    report=dict(scope="Necessary joint and cross gates on shared prefixes. All per-corner "
                "masks agree. No solved-state or global coverage credit.",
        region_sha256=sha(raw),bundle_manifest_sha256=sha((a.bundle/"manifest.json").read_bytes()),
        cross_manifest_sha256=sha((a.cross/"manifest.json").read_bytes()),
        body_indices=ids,prefixes=words,positions_per_run=len(ids)*len(words)*11520,
        prepare_seconds=prepared-start,setup_seconds=setup-prepared,run_seconds=end-setup,
        median_seconds={str(m):median(r["seconds"] for r in result["runs"] if r["mode"]==m)
                        for m in range(3)},result=result)
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("prefixes","result")},indent=2))


if __name__=="__main__":main()
