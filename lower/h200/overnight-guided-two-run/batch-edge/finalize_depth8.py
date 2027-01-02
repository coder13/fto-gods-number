"""Merge completed depth-eight shards and independently audit the exact union."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
work=root.parent
t=time.monotonic()
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(8<<20),b""):h.update(b)
    return h.hexdigest()
def run(args):
    return subprocess.check_output([str(a) for a in args],text=True)
prefixes=[root/f"d8-f{i:02}" for i in range(12)]
receipts=[]
for i,p in enumerate(prefixes):
    d=json.loads(Path(str(p)+".done.json").read_text())
    assert d["frame"]==i
    assert digest(Path(str(p)+".ledger.gz"))==d["ledger_sha256"]
    receipts.append(d)
t0=time.monotonic()
out=root/"d8-union"
tmp=Path(str(out)+".partial.gz")
ledger=Path(str(out)+".ledger.gz")
verified=Path(str(out)+".verification.json")
if ledger.exists() and verified.exists():
    native_log=[json.loads(x) for x in Path(str(out)+".log").read_text().splitlines()]
    stop=next(x for x in native_log if x["event"]=="stop")
    merge=dict(hist=stop["hist"],seconds=stop["elapsed_s"])
    vr=json.loads(verified.read_text())
    assert vr["compressed_bytes"]==ledger.stat().st_size and vr["hist_0_unseen_1_le23_2_le22_3_le21"]==merge["hist"]
    merge_wall=merge["seconds"];verify_wall=vr["verification_seconds"]
else:
    merge=json.loads(run([work/"ledger_merge",tmp,*[str(p)+".ledger.gz" for p in prefixes]]))
    tmp.replace(ledger)
    merge_wall=time.monotonic()-t0
    with Path(str(out)+".samples.tsv").open("wb") as f:
        for p in prefixes:f.write(Path(str(p)+".samples.tsv").read_bytes())
    Path(str(out)+".log").write_text(json.dumps(dict(event="union",frames=12))+"\n"+
        json.dumps(dict(event="stop",hist=merge["hist"],elapsed_s=merge["seconds"]))+"\n")
    t0=time.monotonic()
    verify=run([sys.executable,"-B",root/"verify.py",out,"--ledger"])
    verify_wall=time.monotonic()-t0
    (root/"d8-union-verify.log").write_text(verify)
t0=time.monotonic()
cmp=json.loads(run([work/"ledger_compare",root/"d7.ledger.gz",str(out)+".ledger.gz"]))
cmp_wall=time.monotonic()-t0
assert all(cmp["matrix"][a][b]==0 for a in range(4) for b in range(a))
(root/"d7-v-d8.json").write_text(json.dumps(cmp,indent=2)+"\n")
t0=time.monotonic()
stats=json.loads(run([work/"ledger_stats",root/"d7.ledger.gz",str(out)+".ledger.gz",root/"d7-v-d8-profiles.u16"]))
stats_wall=time.monotonic()-t0
(root/"d7-v-d8-palettes.json").write_text(json.dumps(stats,indent=2)+"\n")
report=dict(scope="One free edge and one named palette; all opposite palettes and corners; 12 frames, all locally reduced ≤8 base openings, deterministic ≤3 edge bridge, two checkerboard runs.",
    per_frame_wall_seconds=[d["wall_seconds"] for d in receipts],
    total_frame_wall_seconds=sum(d["wall_seconds"] for d in receipts if d["wall_seconds"] is not None),
    merge_wall_seconds=merge_wall,verify_wall_seconds=verify_wall,compare_wall_seconds=cmp_wall,
    palette_stats_wall_seconds=stats_wall,finalize_wall_seconds=time.monotonic()-t,
    union_hist=merge["hist"],comparison=cmp,palette_stats=stats,
    limits="No full-slice proof, global novelty, or GPU completion estimate. The actual fixed palette has trivial stabilizer within its side, so no nonidentity paired symmetry transports the bucket within this same named slice.")
(root/"d8-final-report.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2),flush=True)
