"""Compare bounded complete-tail search on held-out actual target prefixes.

Exhaustion applies only to a fixed prefix and its allowed continuations.
This is a CPU pilot, not a complete 23-turn search.
"""
import argparse
from array import array
import gzip
import hashlib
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
    return hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path);p.add_argument("bank",type=Path)
    p.add_argument("output",type=Path);p.add_argument("--region",type=Path,default=REGION)
    p.add_argument("--guided",type=Path,help="independently verified target scrambles for guided-prefix controls")
    p.add_argument("--cap",type=int,default=200000);p.add_argument("--repeats",type=int,default=2)
    a=p.parse_args()
    if a.output.exists() or not 1<=a.cap<=2000000 or not 1<=a.repeats<=3:
        p.error("fresh output, bounded cap and 1–3 repeats required")
    t=time.perf_counter()
    manifest=json.loads((a.bundle/"manifest.json").read_text())
    require(manifest["format"]=="corner-palette-v1","bundle")
    files={n:(a.bundle/n).read_bytes() for n in manifest["sha256"]}
    require(all(sha(b)==manifest["sha256"][n] for n,b in files.items()),"bundle hashes")
    rm=json.loads((a.region/"manifest.json").read_text())
    raw=(a.region/"targets.tsv").read_bytes()
    require(sha(raw)==rm["sha256"]["targets.tsv"],"target hash")
    prov=(a.region/"provenance.tsv").read_bytes()
    require(sha(prov)==rm["sha256"]["provenance.tsv"],"provenance hash")
    targets={k:bytes.fromhex(v) for k,v in (l.split() for l in raw.decode().splitlines())}
    groups={}
    for l in prov.decode().splitlines():
        key,edge,*_=l.split()
        require(sha(targets[key])==key,"target identity")
        groups.setdefault(int(edge),[]).append(key)
    require(len(groups)==32,"edge groups")
    selected=[min(keys,key=lambda k:sha(("joint-tail-v1:"+k).encode())) for _,keys in sorted(groups.items())]
    require(len(set(selected))==32,"distinct targets")
    rng=Random(20270101)
    cases=[]
    for key in selected:
        for rep in range(2):
            w=[]
            for _ in range(15):
                w.append(rng.choice([m for m in range(16) if not w or allow[16*w[-1]+m]]))
            cases.append((key,targets[key],w,8,"target"))
    guided_hash=None
    if a.guided:
        data=a.guided.read_bytes()
        guided_hash=sha(data)
        seen=set()
        for line in data.decode().splitlines():
            key,frame,scramble=line.split()
            require(key in targets and key not in seen, "guided target")
            seen.add(key)
            w=tuple(undo(parse(scramble)))
            require(play(frames[int(frame)],parse(scramble))==targets[key], "guided scramble")
            require(len(w)<=23 and play(targets[key],w) in frames, "guided solution")
            check(targets[key],w)
            if len(w)<15 or not all(allow[16*x+y] for x,y in zip(w,w[1:])):
                continue
            for changed in (0,1,3):
                prefix=list(w[:15-changed])
                while len(prefix)<15:
                    prefix.append(rng.choice([m for m in range(16) if allow[16*prefix[-1]+m]]))
                cases.append((key,targets[key],prefix,8,("guided" if changed==0 else "perturbed")))
    # Positive controls use distinct archived witnesses, leaving two moves.
    bodies=[bytes.fromhex(l.split()[0]) for l in __import__("global_checker_index_residual").GAPS.read_text().splitlines()]
    corners=sorted(corner_tree())
    with gzip.open(a.bank,"rt") as f:
        for l in f:
            r,c,w=l.split();w=parse(w);s=corners[int(c)]+bodies[int(r)]
            if len(w)<3 or not all(allow[16*x+y] for x,y in zip(w,w[1:])):continue
            require(play(s,w) in frames,"control witness")
            cases.append((sha(s),s,w[:-2],2,"control"))
            if sum(c[-1]=="control" for c in cases)==16:break
    require(sum(c[-1]=="control" for c in cases)==16,"controls")
    starts=bytearray()
    for key,s,w,k,kind in cases:
        starts.extend(play(s,w)+bytes([w[-1],k]))
    prepared=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="fto-joint-target-search-") as tmp:
        d=Path(tmp)
        def put(n,b):(d/n).write_bytes(b)
        put("moves",b"".join(moves));put("syms",b"".join(p+c for p,c in group_actions()[::36]))
        put("corners",b"".join(corners));put("sites",bytes(ec.SITES)+bytes(cc.AS))
        put("colours",bytes(ec.COLORS.index(i) if i in ec.COLORS else 255 for i in range(60)))
        put("allow",allow);put("starts",b"");put("joint-controls",b"")
        put("goals",b"".join(frames));put("search-starts",starts)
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
        exe=d/"search"
        subprocess.run(["c++","-O3","-std=c++17",str(Path(__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
        setup=time.perf_counter()
        runs=json.loads(subprocess.check_output([str(exe),str(d),str(a.cap),str(a.repeats)],text=True))
    searched=time.perf_counter()
    for run in runs:
        require(len(run["cases"])==len(cases),"case count")
        for case,result in zip(cases,run["cases"]):
            key,s,prefix,k,kind=case
            if result["status"]=="found":
                tail=parse(result["tail"])
                require(len(tail)<=k,"tail length")
                check(s,prefix+tail)
            if kind=="control":require(result["status"]=="found","planted control")
    for i in range(0,len(runs),2):
        for x,y in zip(runs[i]["cases"],runs[i+1]["cases"]):
            if x["status"]!="capped" and y["status"]!="capped":
                require(x["status"]==y["status"] and x["tail"]==y["tail"],"outcome mismatch")
    summaries=[]
    for run in runs:
        for kind in sorted(set(c[-1] for c in cases)):
            subset=[r for c,r in zip(cases,run["cases"]) if c[-1]==kind]
            summaries.append(dict(joint_first=run["joint_first"],kind=kind,
                statuses={k:sum(r["status"]==k for r in subset) for k in ("found","exhausted","capped")},
                nodes=sum(r["nodes"] for r in subset),joint_cuts=sum(r["joint_cuts"] for r in subset)))
    report=dict(scope="Fixed 15-turn prefixes of actual held-out targets, random and optional guided/perturbed; "
                "bounded eight-turn continuations. Exhaustion only within the given prefix and move-order restrictions. "
                "16 planted two-turn controls. CPU only, no global credit.",
                target_sha256=sha(raw),guided_sha256=guided_hash,bank_sha256=sha(a.bank.read_bytes()),
                bundle_manifest_sha256=sha((a.bundle/"manifest.json").read_bytes()),
                case_manifest_sha256=sha(json.dumps([(k,w,n,kind) for k,s,w,n,kind in cases],separators=(",",":")).encode()),
                cap=a.cap,prepare_seconds=prepared-t,setup_seconds=setup-prepared,
                search_seconds=searched-setup,replay_seconds=time.perf_counter()-searched,
                median_seconds={str(mode):median(r["seconds"] for r in runs if r["joint_first"]==mode)
                                for mode in (False,True)},
                summaries=summaries,runs=runs)
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="runs"},indent=2))


if __name__=="__main__":main()
