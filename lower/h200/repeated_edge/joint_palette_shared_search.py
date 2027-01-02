"""Compare a factored root gate with direct evaluation in bounded full-state search."""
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
import corner_edge_colour_pattern as cc
import edge_center_pattern as ec
from model import allow, corner_tree, frames, group_actions, moves, play, require, undo
from global_checker_palette_masks import REGION
from extend23 import check
from run import parse


def sha(b):
    return sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path);p.add_argument("guided",type=Path)
    p.add_argument("output",type=Path);p.add_argument("--region",type=Path,default=REGION)
    a=p.parse_args()
    if a.output.exists():p.error("fresh output required")
    start=time.perf_counter()
    manifest=json.loads((a.bundle/"manifest.json").read_text())
    require(manifest["format"]=="corner-palette-v1","bundle")
    files={n:(a.bundle/n).read_bytes() for n in manifest["sha256"]}
    require(all(sha(b)==manifest["sha256"][n] for n,b in files.items()),"bundle hashes")
    rm=json.loads((a.region/"manifest.json").read_text())
    raw={n:(a.region/n).read_bytes() for n in ("bodies.tsv","targets.tsv","provenance.tsv")}
    require(all(sha(b)==rm["sha256"][n] for n,b in raw.items()),"region hashes")
    bodies=[bytes.fromhex(l.split()[1]) for l in raw["bodies.tsv"].decode().splitlines()]
    require(len(bodies)==8192 and all(len(b)==36 for b in bodies),"bodies")
    corners=sorted(corner_tree())
    require(files["corners.bin"]==b"".join(corners),"corner order")
    targets={k:bytes.fromhex(v) for k,v in (l.split() for l in raw["targets.tsv"].decode().splitlines())}
    provenance={k:(int(e)*256+int(b),int(c)) for k,e,b,c in
                (l.split() for l in raw["provenance.tsv"].decode().splitlines())}
    for k,(b,c) in provenance.items():
        require(corners[c]+bodies[b]==targets[k] and sha(targets[k])==k,"target provenance")
    rng=Random(20270101);words=[]
    for _ in range(2):
        w=[]
        for _ in range(15):
            w.append(rng.choice([m for m in range(16) if not w or allow[16*w[-1]+m]]))
        words.append(w)
    jobs=[(b,w,"random") for b in (0,2048,4096,6144) for w in words]
    guided=a.guided.read_bytes()
    used=set()
    for key,frame,scramble in sorted((l.split() for l in guided.decode().splitlines()),
                                     key=lambda row:sha(("shared-gate:"+row[0]).encode())):
        w=list(undo(parse(scramble)));b,c=provenance[key]
        require(play(frames[int(frame)],parse(scramble))==targets[key],"guided scramble")
        if b in used or len(w)<15 or not all(allow[16*x+y] for x,y in zip(w,w[1:])):continue
        check(targets[key],w);used.add(b)
        jobs.append((b,w[:15],"guided"))
        if len(used)==2:break
    require(len(used)==2,"guided jobs")
    def padded(w):return bytes(w)+bytes([255])*(16-len(w))
    prepared=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="fto-joint-shared-") as tmp:
        d=Path(tmp)
        def put(n,b):(d/n).write_bytes(b)
        put("moves",b"".join(moves));put("syms",b"".join(p+c for p,c in group_actions()[::36]))
        put("corners",b"".join(corners));put("sites",bytes(ec.SITES)+bytes(cc.AS))
        put("colours",bytes(ec.COLORS.index(i) if i in ec.COLORS else 255 for i in range(60)))
        put("allow",allow);put("starts",b"");put("joint-controls",b"");put("goals",b"".join(frames))
        put("jobs",b"".join(bodies[b]+padded(w) for b,w,_ in jobs))
        for n,src in [("joint-cs","corner-sym-u16le.bin"),("joint-side","side-corner-u16le.bin"),
                      ("joint-dist","distance-u8.bin"),("joint-sp","palette-site-u8.bin"),
                      ("joint-sc","palette-colour-u8.bin"),("joint-action","side-action-u8.bin")]:
            put(n,files[src])
        put("joint-sites",bytes(manifest["sites"]))
        cols=manifest["colours"]
        put("joint-colours",bytes(cols.index(i) if i in cols else 255 for i in range(60)))
        for mod in (ec,cc):
            exe,table=d/(mod.__name__+"-build"),d/(mod.__name__+"-table")
            subprocess.run(["c++","-O3","-std=c++17",str(Path(mod.__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
            mod.build(exe,table)
            table.rename(d/("edge_center_pattern.bin" if mod is ec else "corner_edge_colour_pattern.bin"))
        exe=d/"bench"
        subprocess.run(["c++","-O3","-std=c++17",str(Path(__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
        setup=time.perf_counter()
        result=json.loads(subprocess.check_output([str(exe),str(d),"20000","5000000"],text=True))
    searched=time.perf_counter()
    hit_keys=set();hits=[]
    for j,c,tail in result["hits"]:
        b,w,kind=jobs[j];s=corners[c]+bodies[b]
        solution=w+list(parse(tail))
        check(s,solution)
        key=sha(s);hit_keys.add(key)
        hits.append(dict(job=j,corner=c,target=key,solution="".join(format(m,"x") for m in solution)))
    end=time.perf_counter()
    runs=result["runs"]
    require(len({(r["nodes"],r["found"],r["exhausted"],r["capped"]) for r in runs})==1,"run mass")
    direct=median(r["seconds"] for r in runs if not r["cached"])
    cached=median(r["seconds"] for r in runs if r["cached"])
    report=dict(scope="Bounded full-state suffix search after shared 15-turn prefixes. "
                "Four bodies with two random prefixes each and two guided bodies. "
                "No global credit; hits can overlap known solutions and each other.",
        region_hashes={n:sha(b) for n,b in raw.items()},bundle_sha256=sha((a.bundle/"manifest.json").read_bytes()),
        guided_sha256=sha(guided),jobs=[dict(body=b,prefix=w,kind=k) for b,w,k in jobs],
        cap_per_target=20000,total_node_cap=5000000,targets_per_run=len(jobs)*11520,
        prepare_seconds=prepared-start,setup_seconds=setup-prepared,search_seconds=searched-setup,
        replay_seconds=end-searched,unique_replayed_targets=len(hit_keys),median_direct_seconds=direct,
        median_cached_seconds=cached,speed_ratio=direct/cached,runs=runs,hits=hits)
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("jobs","hits")},indent=2))


if __name__=="__main__":main()
