"""Run one bounded costed transport experiment after the depth-eight baseline."""
from pathlib import Path
import argparse,json,subprocess,sys,time
p=argparse.ArgumentParser();p.add_argument("depth",type=int,choices=(6,7,8));a=p.parse_args()
root=Path(__file__).resolve().parent;work=root.parent;model=work/"model.bin"
body=work/"batch-edge/body.hex";baseline=work/"batch-edge/d8-union.ledger.gz"
t=time.monotonic()
def run(args,stderr=None):
    subprocess.run([str(x) for x in args],check=True,stderr=stderr,timeout=1800)
if not (root/"sym.bin").exists():
    run([sys.executable,"-B",root/"prepare.py"])
with (root/"report.json").open("w") as log:
    run([root/"search",model,body,root/"sym.bin",root/"actions.tsv"],log)
with (root/"edge-kernel.json").open("w") as log:
    run([root/"edge_kernel",model,root/"edge-kernel.tsv"],log)
run([sys.executable,"-B",root/"palette_reuse.py"])
run([sys.executable,"-B",root/"kernel_audit.py"])
prefix="cheap"+str(a.depth)
with (root/(prefix+".log")).open("w") as log:
    run([root/"batch_cheap",model,body,a.depth,root/prefix,root/(prefix+".ledger.gz")],log)
run([sys.executable,"-B",root/"audit_cheap.py",prefix])
samples="transport-samples"+str(a.depth)+".tsv"
with (root/("union"+str(a.depth)+".json")).open("w") as log:
    run([root/"union_stream",model,root/"actions.tsv",root/(prefix+".ledger.gz"),baseline,
         root/(prefix+".samples.tsv"),root/samples],log)
run([sys.executable,"-B",root/"verify.py","--source",prefix,"--samples",samples,
     "--output","verification"+str(a.depth)+".json"])
print("Elapsed wall seconds",time.monotonic()-t,flush=True)
