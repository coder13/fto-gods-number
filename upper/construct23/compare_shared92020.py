"""Compare trial receipts with the fixed shared92020 inventory.

Input TSV: task, corner rank, goal frame, solution word (hex moves), source.
Counts are exact fixed-frame states on the eight frozen bodies. This does not
identify symmetry-equivalent states or claim global novelty.
"""
from pathlib import Path
from collections import Counter
import argparse, gzip, hashlib, json, sys, time, re
from emit_shared92020 import load, D
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"lower/h200"))
from model import corner_tree, frames, play
from extend23 import check

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("trial",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--geometric-every",type=int,default=251)
    p.add_argument("--lean",action="store_true",help="emit unverified Lean receipts for new states")
    p.add_argument("--lean-namespace",default="SharedTrial",help="Lean namespace component for emitted receipts")
    p.add_argument("--prior",type=Path,action="append",default=[],help="previous verified delta directory; repeat in chronological order")
    a=p.parse_args()
    if a.geometric_every < 1: p.error("--geometric-every must be positive")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*",a.lean_namespace):
        p.error("--lean-namespace must be a single Lean identifier")
    if a.out.resolve()==D.resolve() or D.resolve() in a.out.resolve().parents:
        p.error("use a separate output directory")
    if a.out.exists() and any(a.out.iterdir()): p.error("output directory must be empty")
    started=time.monotonic()
    data,bodies,baseline=load()
    assert len(bodies)==len(set(bodies))==8
    bodies=[bytes.fromhex(b) for b in bodies]
    corners=sorted(corner_tree())
    assert len(corners)==11520
    universe={(t,k) for t in range(8) for k in range(11520)}
    before=set(baseline)
    assert len(before)==92020 and before<=universe
    prior_sha=[]
    for prior in a.prior:
        prior_audit=json.loads((prior/"audit.json").read_text())
        assert prior_audit["baseline_sha256"]==data["input_sha256"]
        prior_raw=(prior/"new.tsv").read_bytes()
        digest=sha(prior_raw)
        assert digest==prior_audit["new_tsv_sha256"]
        prior_keys={(int(t),int(k)) for t,k,g,w,src in
                    (line.split() for line in prior_raw.decode().splitlines())}
        assert len(prior_keys)==len(prior_raw.decode().splitlines()) and prior_keys<=universe
        assert not before & prior_keys
        before |= prior_keys
        prior_sha.append(digest)
    raw=a.trial.read_bytes()
    trial=gzip.decompress(raw) if a.trial.suffix==".gz" else raw
    seen=set()
    added={}
    counts=Counter()
    errors=[]
    for line_no,line in enumerate(trial.decode().splitlines(),1):
        if not line.strip(): continue
        counts["rows"]+=1
        try:
            t,k,g,w,source=line.split()
            t,k,g=int(t),int(k),int(g)
            key=(t,k)
            if key not in universe or not 0<=g<12: raise ValueError("index or goal")
            if not 0<=len(w)<=23 or any(c not in "0123456789abcdef" for c in w):
                raise ValueError("word")
            if key in seen: counts["repeated_trial_rows"]+=1
            seen.add(key)
            if key in before:
                counts["baseline_rows"]+=1
                continue
            if key in added:
                counts["repeated_accepted_rows"]+=1
                continue
            state=corners[k]+bodies[t]
            moves=[int(c,16) for c in w]
            if play(state,moves)!=frames[g]: raise ValueError("native replay")
            if len(added)%a.geometric_every==0:
                if check(state,moves)!=frames[g]: raise ValueError("geometric replay")
                counts["geometric_replays"]+=1
            added[key]=(g,w,source)
            counts["new_native_replays"]+=1
        except (ValueError, IndexError, AssertionError) as exc:
            counts["invalid_rows"]+=1
            errors.append({"line":line_no,"reason":str(exc)})
    after=before|added.keys()
    holes=sorted(universe-after)
    rows=[]
    for t in range(8):
        old=sum(u==t for u,k in before)
        new=sum(u==t for u,k in added)
        rows.append(dict(task=t,before=old,added=new,after=old+new,remaining=11520-old-new))
    a.out.mkdir(parents=True,exist_ok=True)
    receipts="".join(f"{t}\t{k}\t{g}\t{w}\t{s}\n" for (t,k),(g,w,s) in sorted(added.items()))
    (a.out/"new.tsv").write_text(receipts)
    (a.out/"holes.tsv").write_text("task\trank\tstate_hex\tsha256\n"+"".join(
        f"{t}\t{k}\t{(x:=corners[k]+bodies[t]).hex()}\t{sha(x)}\n" for t,k in holes))
    if a.lean and added:
        from emit_lift78 import emit
        lean_dir=a.out/"lean"
        lean_dir.mkdir()
        proof_rows=[dict(index=11520*t+k,state=(corners[k]+bodies[t]).hex(),
                         goal=g,word=w) for (t,k),(g,w,_) in sorted(added.items())]
        for j in range(0,len(proof_rows),6):
            source=emit(proof_rows[j:j+6],j//6).replace("Fto.Construct23.Lift78",
                                                       "Fto.Construct23."+a.lean_namespace)
            (lean_dir/f"Part{j//6}.lean").write_text(source)
    report=dict(baseline_sha256=data["input_sha256"],prior_delta_sha256=prior_sha,trial_sha256=sha(raw),
                counts=dict(counts),errors=errors,per_task=rows,
                before=len(before),added=len(added),after=len(after),remaining=len(holes),
                new_tsv_sha256=sha(receipts.encode()),lean_sources_emitted=bool(a.lean and added),elapsed_seconds=time.monotonic()-started,
                scope="Exact full physical states in the eight fixed frames. Existing keys are counted as overlaps without rechecking their trial words. New words all native-replayed; geometric sampling only. No symmetry or global novelty credit.")
    (a.out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("before","added","after","remaining","counts","elapsed_seconds")}))
if __name__=="__main__": main()
