"""Compare scalar and SIMD reverse replay on the same frozen positive rows."""
import argparse
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import subprocess
import tempfile
import time

from dual_replay import tables
from extend23 import check

HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--passes",type=int,default=16,choices=range(1,33))
    a=p.parse_args()
    if a.output.exists():p.error("fresh output required")
    t=time.perf_counter()
    rows=[]
    with gzip.open(a.archive,"rt") as f:
        for r in csv.DictReader(f,delimiter="\t"):
            s=bytes.fromhex(r["position"])
            w=bytes(int(c,16) for c in r["solution"]) if r["solution"]!="-" else b""
            if len(s)!=60 or len(w)>23:raise ValueError("record")
            rows.append((s,w))
    if not rows:raise ValueError("empty")
    for s,w in rows[::max(1,len(rows)//64)]:check(s,list(w))
    single=b"".join(s+bytes([len(w)])+w+bytes(23-len(w)) for s,w in rows)
    records=single*a.passes
    prepared=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="fto-simd-replay-") as tmp:
        d=Path(tmp)
        (d/"tables").write_bytes(tables());(d/"records").write_bytes(records)
        builds={}
        for label,source in [("scalar","reverse_replay.cpp"),("simd","simd_reverse_replay.cpp")]:
            t0=time.perf_counter()
            subprocess.run(["c++","-O3","-std=c++17",str(HERE/source),"-o",str(d/label)],check=True)
            builds[label]=time.perf_counter()-t0
        def run(label,k,path):
            return subprocess.run([str(d/label),str(d/"tables"),str(path),str(k)],
                                  capture_output=True,text=True)
        subprocess.run(["c++","-O2","-std=c++17","-DFTO_SIMD_VALIDATE",
                        str(HERE/"simd_reverse_replay.cpp"),"-o",str(d/"validate")],check=True)
        valid_run=run("validate",4,d/"records")
        if valid_run.returncode or int(valid_run.stdout)!=len(rows)*a.passes:
            raise ValueError(("SIMD scalar cross-check",valid_run.stderr))
        valid=records[:84]
        for bad in (bytes([255])+valid[1:],valid[:60]+bytes([24])+valid[61:],valid[:-1]):
            (d/"bad").write_bytes(bad)
            for label in ("scalar","simd"):
                if run(label,3,d/"bad").returncode==0:raise ValueError("corrupt record accepted")
        variants=[(label,k) for k in (2,3,4) for label in ("scalar","simd")]
        runs=[]
        for rep in range(4):
            for label,k in (variants if rep%2==0 else reversed(variants)):
                t0=time.perf_counter();r=run(label,k,d/"records");elapsed=time.perf_counter()-t0
                if r.returncode or int(r.stdout)!=len(rows)*a.passes:raise ValueError((label,k,r.stderr))
                runs.append(dict(round=rep,variant=label,chunk=k,seconds=elapsed))
    result=dict(scope="CPU dual-model reverse replay; includes process and chunk initialization. "
                "ARM64 uses NEON table lookups, other architectures use scalar fallback. "
                "No search or GPU timing.",
                records=len(rows)*a.passes,distinct_input_rows=len(rows),passes=a.passes,
                simd_scalar_permutations_checked=True,archive_sha256=sha256(a.archive.read_bytes()).hexdigest(),
                records_sha256=sha256(records).hexdigest(),prepare_seconds=prepared-t,
                compile_seconds=builds,corruption_controls=3,runs=runs,
                median_seconds={f"{label}-{k}":median(r["seconds"] for r in runs
                    if r["variant"]==label and r["chunk"]==k) for label,k in variants})
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result["median_seconds"]))

if __name__=="__main__":main()
