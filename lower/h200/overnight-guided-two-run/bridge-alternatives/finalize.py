"""Verify the alternate-bridge pilot and price its exact union with depth eight."""
from pathlib import Path
import json,subprocess,sys,time
root=Path(__file__).resolve().parent;work=root.parent;t=time.monotonic()
def run(cmd):
    return json.loads(subprocess.check_output([str(x) for x in cmd],text=True))
verified=run([sys.executable,"-B",work/"batch-edge/verify.py",root/"d6","--ledger"])
cmp=run([work/"ledger_compare",work/"batch-edge/d8-union.ledger.gz",root/"d6.ledger.gz"])
merged=run([work/"ledger_merge",root/"d8-plus-alt.ledger.gz",work/"batch-edge/d8-union.ledger.gz",root/"d6.ledger.gz"])
stats=run([work/"ledger_stats",work/"batch-edge/d8-union.ledger.gz",root/"d8-plus-alt.ledger.gz"])
m=cmp["matrix"]
gain={f"le{24-k}":sum(m[i][j] for i in range(k) for j in range(k,4)) for k in (1,2,3)}
a,b=merged["hist"],json.loads((work/"batch-edge/d8-final-report.json").read_text())["union_hist"]
assert (gain["le23"],gain["le22"],gain["le21"])==(b[0]-a[0],a[2]+a[3]-b[2]-b[3],a[3]-b[3])
out=dict(scope="Fixed edge and palette, all frames, base ≤6 and all distinct ≤3 physical bridges, followed by two runs.",
         comparison=cmp,new_over_d8=gain,union=merged,palette_stats=stats,
         verification={k:v for k,v in verified.items() if k not in ("native","scope")},
         total_postprocess_seconds=time.monotonic()-t)
(root/"report.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(gain),flush=True)
