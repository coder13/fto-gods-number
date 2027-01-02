"""Compare complete bounded continuations with and without a shared root filter."""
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

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import corner_edge_colour_pattern as cc
import edge_center_pattern as ec
from extend23 import check
from global_checker_palette_masks import REGION
from model import allow, corner_tree, frames, group_actions, moves, play, require, step, undo

def sha(b):return sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("bundle","cross","descent","descent_report","ratio","output"):
        p.add_argument(n,type=Path)
    p.add_argument("--region",type=Path,default=REGION)
    p.add_argument("--bodies",type=int,default=4,choices=range(1,17))
    p.add_argument("--prefixes",type=int,default=4,choices=range(2,9))
    p.add_argument("--corners",type=int,default=256,choices=range(1,1025))
    p.add_argument("--cap",type=int,default=50000,choices=range(1,1000001))
    a=p.parse_args()
    require(not a.output.exists(),"fresh output")
    start=time.perf_counter()
    m=json.loads((a.bundle/"manifest.json").read_text())
    files={n:(a.bundle/n).read_bytes() for n in m["sha256"]}
    require(all(sha(b)==m["sha256"][n] for n,b in files.items()),"bundle")
    cm=json.loads((a.cross/"manifest.json").read_text())
    require(sha((a.cross/"routes").read_bytes())=="b56908c337f462c211ce09d63aab7ed7a4b4c04575c5a73a6530cb5a5ca547cd"
            and sha((a.cross/"sites").read_bytes())=="d998c355375502ee7137b8677fbcea6ec458554463db9a4070ef208c4e7aab36"
            and all(sha((a.cross/str(i)/"distance").read_bytes())==t["sha256"]
                    for i,t in enumerate(cm["tables"])),"cross tables")
    dr=json.loads(a.descent_report.read_text());mask=a.descent.read_bytes();ratio=a.ratio.read_bytes()
    require(sha(mask)==dr["mask_sha256"]=="cdc2c59098c0865aa456917529b788b14819fbb46b8b9b0afb8716b3ef6e8268"
            and sha(ratio)=="4be1ffdcbac5174c7decef245558c8b1b4443130ceabdb271f139918139f2676"
            and dr["bundle_manifest_sha256"]==sha((a.bundle/"manifest.json").read_bytes()),"bounds")
    rm=json.loads((a.region/"manifest.json").read_text())
    raw=(a.region/"bodies.tsv").read_bytes()
    require(sha(raw)==rm["sha256"]["bodies.tsv"],"region")
    bodies=[]
    for line in raw.decode().splitlines():
        i,h=line.split();b=bytes.fromhex(h)
        require(int(i)==len(bodies) and len(b)==36,"body");bodies.append(b)
    require(len(bodies)==8192,"region size")
    rng=Random(20270103)
    ids=rng.sample(range(len(bodies)),a.bodies)
    corners=sorted(corner_tree());picks=sorted(rng.sample(range(11520),a.corners))
    words=[]
    for i in range(a.prefixes):
        w=[]
        for j in range(14+i%2):
            w.append(rng.choice([v for v in range(16) if not w or allow[16*w[-1]+v]]))
        words.append(w)
    planted=[];planted_orig=[]
    for i in range(16):
        walk=[]
        for j in range(14+i%2+2+i%3):
            walk.append(rng.choice([v for v in range(16) if not walk or allow[16*walk[-1]+v]]))
        n=14+i%2
        state=play(frames[i%len(frames)],undo(walk))
        after=play(state,walk[:n])
        check(state,walk)
        planted.append(after+bytes([walk[n-1],len(walk)-n]))
        planted_orig.append((state,walk[:n]))
    def mapping(p):
        inv=bytes(p.index(i) for i in range(60))
        return bytes(moves.index(step(inv,step(v,p))) for v in moves)
    require(files["corners.bin"]==b"".join(corners),"corner order")
    prepared=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="fto-cross-search-") as tmp:
        d=Path(tmp)
        def put(n,b):(d/n).write_bytes(b)
        put("moves",b"".join(moves));put("syms",b"".join(p+c for p,c in group_actions()[::36]))
        put("corners",b"".join(corners));put("sites",bytes(ec.SITES)+bytes(cc.AS))
        put("colours",bytes(ec.COLORS.index(i) if i in ec.COLORS else 255 for i in range(60)))
        put("allow",allow);put("starts",b"");put("joint-controls",b"");put("goals",b"".join(frames))
        put("bodies",b"".join(bodies[i] for i in ids))
        put("prefixes",b"".join(bytes(w)+bytes([255])*(16-len(w)) for w in words))
        put("corner-picks",b"".join(i.to_bytes(2,"little") for i in picks))
        put("positive-controls",b"".join(planted))
        for n,src in [("joint-cs","corner-sym-u16le.bin"),("joint-side","side-corner-u16le.bin"),
                      ("joint-dist","distance-u8.bin"),("joint-sp","palette-site-u8.bin"),
                      ("joint-sc","palette-colour-u8.bin"),("joint-action","side-action-u8.bin")]:
            put(n,files[src])
        put("joint-sites",bytes(m["sites"]))
        put("joint-colours",bytes(m["colours"].index(i) if i in m["colours"] else 255 for i in range(60)))
        put("descent",mask);put("weighted-R",ratio)
        put("gm",bytes(x for row in dr["symmetry_move_images"] for x in row))
        put("sm",mapping(files["side-action-u8.bin"][:60]))
        for mod in (ec,cc):
            exe,table=d/(mod.__name__+"-build"),d/(mod.__name__+"-table")
            subprocess.run(["c++","-O3","-std=c++17",str(Path(mod.__file__).with_suffix(".cpp")),
                            "-o",str(exe)],check=True)
            mod.build(exe,table)
            table.rename(d/("edge_center_pattern.bin" if mod is ec else "corner_edge_colour_pattern.bin"))
        exe=d/"search"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"cross_palette_batch_search.cpp"),
                        "-o",str(exe)],check=True)
        setup=time.perf_counter()
        result=json.loads(subprocess.check_output([str(exe),str(d),str(a.cross.resolve()),str(a.cap)],text=True))
    searched=time.perf_counter()
    unique=set();solutions=0
    k=0
    for b in ids:
        for w in words:
            for c in picks:
                status,tail=result["cases"][k];k+=1
                if status==1:
                    s=corners[c]+bodies[b]
                    check(s,w+[int(x,16) for x in tail])
                    unique.add(s);solutions+=1
    require(len(result["control_tails"])==len(planted_orig),"control count")
    for (state,prefix),tail in zip(planted_orig,result["control_tails"]):
        check(state,prefix+[int(x,16) for x in tail])
    case_digest=sha(json.dumps(result.pop("cases"),separators=(",",":")).encode())
    report=dict(case_sha256=case_digest,scope="Bounded CPU continuation search on fixed prefixes, with and without "
                "factored joint/cross root prefilter. Full physical replay of every hit. "
                "A cap is inconclusive; exhausted searches are restricted to the chosen prefix.",
        bundle_sha256=sha((a.bundle/"manifest.json").read_bytes()),
        cross_sha256=sha((a.cross/"manifest.json").read_bytes()),region_sha256=sha(raw),
        body_indices=ids,corner_indices=picks,prefixes=words,cap=a.cap,
        tasks=k,planted_controls=len(planted),verified_hits=solutions,unique_solved_targets=len(unique),
        prepare_seconds=prepared-start,setup_seconds=setup-prepared,
        search_seconds=searched-setup,replay_seconds=time.perf_counter()-searched,
        median_seconds={str(m):median(r["seconds"] for r in result["runs"] if r["mode"]==m)
                        for m in (0,1)},result=result)
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in
                      ("body_indices","corner_indices","prefixes","result")},indent=2))
    print(result["runs"])

if __name__=="__main__":main()
