"""Compare exact projected lookahead masks with joint-first fixed-prefix DFS."""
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
from model import allow, corner_tree, frames, group_actions, moves, play, require, step, undo
from global_checker_palette_masks import REGION
from extend23 import check
from run import parse


def sha(b):return sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("bundle","mask","mask_report","guided","output"):p.add_argument(n,type=Path)
    p.add_argument("--region",type=Path,default=REGION)
    p.add_argument("--cap",type=int,default=100000)
    a=p.parse_args()
    require(not a.output.exists() and 1<=a.cap<=1000000,"fresh output and bounded cap")
    start=time.perf_counter()
    m=json.loads((a.bundle/"manifest.json").read_text())
    files={n:(a.bundle/n).read_bytes() for n in m["sha256"]}
    require(all(sha(b)==m["sha256"][n] for n,b in files.items()),"bundle")
    mr=json.loads(a.mask_report.read_text());mask=a.mask.read_bytes()
    require(mr["format"]=="canonical-descents-nonascending-u32le-v2" and
            sha(mask)==mr["mask_sha256"] and
            sha((a.bundle/"manifest.json").read_bytes())==mr["bundle_manifest_sha256"],"mask")
    gm=mr["symmetry_move_images"]
    def mapping(p):
        ip=bytes(p.index(i) for i in range(60))
        return [moves.index(step(ip,step(v,p))) for v in moves]
    syms=[p for p,c in group_actions()
          if {p[i] for i in cc.AS}==set(cc.AS) and {c[i] for i in m["colours"]}==set(m["colours"])]
    require(gm==[mapping(p) for p in syms],"move images")
    sm=mapping(files["side-action-u8.bin"][:60])
    rm=json.loads((a.region/"manifest.json").read_text())
    raw={n:(a.region/n).read_bytes() for n in ("targets.tsv","provenance.tsv","bodies.tsv")}
    require(all(sha(b)==rm["sha256"][n] for n,b in raw.items()),"region")
    targets={k:bytes.fromhex(v) for k,v in (l.split() for l in raw["targets.tsv"].decode().splitlines())}
    provenance={k:(int(e)*256+int(b),int(c)) for k,e,b,c in
                (l.split() for l in raw["provenance.tsv"].decode().splitlines())}
    bodies=[bytes.fromhex(l.split()[1]) for l in raw["bodies.tsv"].decode().splitlines()]
    corners=sorted(corner_tree())
    require(files["corners.bin"]==b"".join(corners),"corners")
    for k,(b,c) in provenance.items():
        require(corners[c]+bodies[b]==targets[k] and sha(targets[k])==k,"provenance")
    rng=Random(20270101)
    cases=[]
    for key in sorted(targets,key=lambda k:sha(("mask-holdout:"+k).encode()))[:16]:
        w=[]
        for _ in range(11):
            w.append(rng.choice([m for m in range(16) if not w or allow[16*w[-1]+m]]))
        cases.append((key,targets[key],w,12,"random"))
    guided=a.guided.read_bytes()
    n=0
    for key,f,scr in sorted((l.split() for l in guided.decode().splitlines()),
                             key=lambda row:sha(("mask-guided:"+row[0]).encode())):
        w=list(undo(parse(scr)))
        require(play(frames[int(f)],parse(scr))==targets[key],"guided scramble")
        if len(w)<15 or not all(allow[16*x+y] for x,y in zip(w,w[1:])):continue
        check(targets[key],w)
        cases.append((key,targets[key],w[:11],12,"guided"))
        if n<8:
            v=w[:9]
            while len(v)<11:v.append(rng.choice([m for m in range(16) if allow[16*v[-1]+m]]))
            cases.append((key,targets[key],v,12,"perturbed"))
        n+=1
        if n==16:break
    require(n==16,"guided count")
    controls=0
    for key,s in sorted(targets.items())[:8]:
        w=[rng.randrange(16) for _ in range(2)]
        x=play(frames[0],w)
        cases.append((sha(x),x,list(undo(w)),2,"control"))
        controls+=1
    prepared=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="fto-mask-search-") as tmp:
        d=Path(tmp)
        def put(n,b):(d/n).write_bytes(b)
        put("moves",b"".join(moves));put("syms",b"".join(p+c for p,c in group_actions()[::36]))
        put("corners",b"".join(corners));put("sites",bytes(ec.SITES)+bytes(cc.AS))
        put("colours",bytes(ec.COLORS.index(i) if i in ec.COLORS else 255 for i in range(60)))
        put("allow",allow);put("starts",b"");put("joint-controls",b"")
        put("goals",b"".join(frames));put("descent",mask)
        put("gm",bytes(x for row in gm for x in row));put("sm",bytes(sm))
        put("search-starts",b"".join(play(s,w)+bytes([w[-1],k]) for _,s,w,k,_ in cases))
        for n,src in [("joint-cs","corner-sym-u16le.bin"),("joint-side","side-corner-u16le.bin"),
                      ("joint-dist","distance-u8.bin"),("joint-sp","palette-site-u8.bin"),
                      ("joint-sc","palette-colour-u8.bin"),("joint-action","side-action-u8.bin")]:
            put(n,files[src])
        put("joint-sites",bytes(m["sites"]))
        put("joint-colours",bytes(m["colours"].index(i) if i in m["colours"] else 255 for i in range(60)))
        for mod in (ec,cc):
            exe,table=d/(mod.__name__+"-build"),d/(mod.__name__+"-table")
            subprocess.run(["c++","-O3","-std=c++17",str(Path(mod.__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
            mod.build(exe,table)
            table.rename(d/("edge_center_pattern.bin" if mod is ec else "corner_edge_colour_pattern.bin"))
        exe=d/"search"
        subprocess.run(["c++","-O3","-std=c++17",str(Path(__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
        setup=time.perf_counter()
        runs=json.loads(subprocess.check_output([str(exe),str(d),str(a.cap),str(len(cases)*a.cap)],text=True))
    searched=time.perf_counter()
    for run in runs:
        for arow,brow in zip(runs[0]["cases"],run["cases"]):
            if arow[0]!=2 and brow[0]!=2:
                require(arow[:2]==brow[:2],"completed outcome mismatch")
        require(len(run["cases"])==len(cases),"case count")
        for (_,s,w,k,kind),(status,tail,nodes) in zip(cases,run["cases"]):
            if status==1:
                tail=parse(tail) if tail else []
                require(len(tail)<=k,"tail budget")
                check(s,w+tail)
            if kind=="control":require(status==1,"planted control")
    result=dict(scope="Fixed-prefix full-state CPU DFS. Mode 0 joint-first, 1 common-move masks "
                "at budgets 2–11, 2 masks only at 8–9. No global or GPU credit.",
        bundle_sha256=mr["bundle_manifest_sha256"],mask_sha256=sha(mask),
        region_sha256={n:sha(b) for n,b in raw.items()},guided_sha256=sha(guided),
        case_manifest_sha256=sha(json.dumps([(k,w,n,kind) for k,s,w,n,kind in cases],separators=(",",":")).encode()),
        case_manifest=[dict(target=k,prefix=w,budget=n,kind=kind) for k,s,w,n,kind in cases],
        cases=len(cases),cap=a.cap,total_node_cap=len(cases)*a.cap,prepare_seconds=prepared-start,setup_seconds=setup-prepared,
        search_seconds=searched-setup,replay_seconds=time.perf_counter()-searched,
        medians={str(m):median(r["seconds"] for r in runs if r["mode"]==m) for m in range(3)},runs=runs)
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="runs"},indent=2))
    for r in runs:print({k:v for k,v in r.items() if k!="cases"})


if __name__=="__main__":main()
