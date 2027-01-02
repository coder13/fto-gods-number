"""Compare canonical conditional block keys and matched-pipeline overlap."""
import argparse, json, gzip
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("root",type=Path)
a=p.parse_args()
def read(path):
    if path.exists(): return path.read_text()
    with gzip.open(str(path)+".gz","rt") as f: return f.read()
result={}
for n in range(2):
    full=a.root/f"{n}-full"
    lines=read(full/"classes.txt").splitlines()
    z={s[2:] for s in lines if s.startswith("Z ")}
    mixed=[s[2:] for s in lines if s.startswith("M ")]
    f=set(mixed)|z
    assert f==set(read(full/"keys.txt").splitlines())
    assert len(mixed)==len(read(full/"receipts.tsv").splitlines())
    overlap_rows={int(s.split()[0]) for s in read(full/"overlap.tsv").splitlines()}
    overlap={mixed[i] for i in overlap_rows}
    panel={"full_zero":len(z),"full_mixed":len(mixed),
           "matched_pipeline_overlap":len(overlap),"modes":{}}
    for mode in ("full","short","degree","aa-plus","depth","depth-degree"):
        d=a.root/f"{n}-{mode}"
        keys=set(read(d/"keys.txt").splitlines())
        assert keys<=f
        retained=(keys&set(mixed))-overlap
        target=set(mixed)-overlap
        panel["modes"][mode]={
            "blocks":len(keys),"missing_vs_full":len(f-keys),
            "missing_zero":len(z-keys),
            "missing_mixed":len(set(mixed)-keys),
            "mixed_after_full_zero_and_matched_pipeline":len(retained),
            "missing_mixed_after_matched_pipeline":len(target-retained),
            "generation_seconds":float(read(d/"time.log").split()[1]),
            "mixed_audit_seconds":float(read(d/"audit-time.log").split()[1])}
    result[str(n)]=panel
print(json.dumps(result,indent=2))
