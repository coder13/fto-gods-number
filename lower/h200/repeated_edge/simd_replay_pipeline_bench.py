"""Measure replay and exact full-state dedup in the Python verifier pipeline."""
import argparse
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import time

from dual_replay import DualVerifier
from extend23 import check

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    if a.output.exists():p.error("fresh output required")
    with gzip.open(a.archive,"rt") as f:
        rows=[(bytes.fromhex(r["position"]),
               tuple(int(c,16) for c in r["solution"]) if r["solution"]!="-" else ())
              for r in csv.DictReader(f,delimiter="\t")]
    if not rows:raise ValueError("empty")
    for s,w in rows[::max(1,len(rows)//64)]:check(s,w)
    runs=[];expected=None
    for label in ("scalar","simd","simd","scalar","scalar","simd"):
        t=time.perf_counter()
        with DualVerifier(chunk_size=2,reverse_physical=True,simd_reverse=label=="simd") as v:
            ready=time.perf_counter()
            for rep in range(3):
                if rep:v.reset()
                begin=time.perf_counter()
                for s,w in rows:v.add(s,w)
                written=time.perf_counter()
                count=v.verify()
                verified=time.perf_counter()
                # Exact full native keys, no symmetry credit.
                keys={s for s,w in rows}
                signature=sha256(b"".join(sorted(keys))).hexdigest()
                end=time.perf_counter()
                result=(count,len(keys),signature)
                if expected is None:expected=result
                if result!=expected:raise ValueError("union mismatch")
                runs.append(dict(variant=label,pass_index=rep,setup_seconds=ready-t if not rep else 0,
                                 enqueue_seconds=written-begin,verify_seconds=verified-written,
                                 dedup_seconds=end-verified,cycle_seconds=end-begin,
                                 cold_total_seconds=(end-t) if not rep else None))
    result=dict(scope="CPU replay, queue and exact full-site dedup on frozen positive rows. "
                "Archive parsing excluded; cold totals include compilation. Warm cycles reuse "
                "the Python verifier but launch the native verifier anew. No GPU or new coverage.",
                archive_sha256=sha256(a.archive.read_bytes()).hexdigest(),rows=len(rows),
                unique_states=expected[1],union_sha256=expected[2],runs=runs,
                median_cycle_seconds={v:median(r["cycle_seconds"] for r in runs
                    if r["variant"]==v and r["pass_index"]>0) for v in ("scalar","simd")})
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result["median_cycle_seconds"]))
if __name__=="__main__":main()
