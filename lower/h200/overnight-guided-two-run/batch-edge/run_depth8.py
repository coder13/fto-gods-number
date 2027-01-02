"""Bounded local 12-frame run. Completed shards survive interruption."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys,time
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
work=root.parent
model=work/"model.bin"
deadline=float(os.environ.get("FTO_DEADLINE",time.time()+6*3600))
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(8<<20),b""):h.update(b)
    return h.hexdigest()
def native(p):
    rows=[json.loads(x) for x in Path(str(p)+".log").read_text().splitlines() if x.startswith("{")]
    return next(x for x in rows if x["event"]=="stop")
def receipt(p,frame,wall=None):
    stop=native(p);ledger=Path(str(p)+".ledger.gz")
    assert ledger.stat().st_size>1000 and sum(stop["hist"])==4257792000
    result=dict(frame=frame,wall_seconds=wall,native_stop=stop,ledger_bytes=ledger.stat().st_size,
        ledger_sha256=digest(ledger),scope="All locally reduced base openings ≤8, deterministic ≤3 edge bridge, two runs, fixed edge and named palette.")
    Path(str(p)+".done.json").write_text(json.dumps(result,indent=2)+"\n")
for i in range(12):
    p=root/f"d8-f{i:02}"
    done=Path(str(p)+".done.json")
    if done.exists():continue
    if time.time()+1200>deadline:raise SystemExit("Deadline reserve reached")
    if shutil.disk_usage(root).free<6*(1<<30):raise SystemExit("Disk reserve reached")
    partial=Path(str(p)+".partial")
    for suffix in (".log",".samples.tsv",".ledger.gz"):
        Path(str(partial)+suffix).unlink(missing_ok=True)
    t=time.monotonic()
    with Path(str(partial)+".log").open("w") as log:
        subprocess.run([str(work/"batch_exhaust"),str(model),str(root/"body.hex"),"8",
            str(partial),str(partial)+".ledger.gz",str(i),str(i+1)],
            stderr=log,stdout=subprocess.DEVNULL,check=True,timeout=1200)
    native(partial)
    for suffix in (".log",".samples.tsv",".ledger.gz"):
        os.replace(str(partial)+suffix,str(p)+suffix)
    receipt(p,i,time.monotonic()-t)
    print(f"frame {i} complete in {time.monotonic()-t:.1f}s",flush=True)
print("all frames complete",flush=True)
