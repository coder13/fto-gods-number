"""Independent dual-model audit of the selected-slice witness receipts."""
from pathlib import Path
from collections import Counter
import gzip,hashlib,json
from family_wave_dual import check
from global_checker_guard_slice_seeds import ROOT,S,key
from model import frames,play

def main():
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in plan['rows'] for o in r['color_orbits']]
    path=ROOT/'results/global-checker-guard-slice-witnesses.tsv.gz'
    expected=json.loads((ROOT/'results/global-checker-guard-slice-expand.json').read_text())
    seen=set();counts=Counter();lengths=Counter();digest=hashlib.sha256()
    with gzip.open(path,'rb') as f:
        for line in f:
            digest.update(line)
            rid,h,w=line.decode().strip().split('\t');rid=int(rid)
            x=bytes.fromhex(h);word=[int(c,16) for c in w]
            assert x not in seen and key(x,reps[rid][0])==reps[rid]
            check(x,word,21)
            seen.add(x);counts[rid]+=1;lengths[len(word)]+=1
    assert [counts[i] for i in range(len(reps))]==expected['named_slice_counts']
    assert digest.hexdigest()==expected['receipts_uncompressed_sha256']
    return dict(states=len(seen),slices=len(counts),length_histogram=dict(sorted(lengths.items())),
        uncompressed_sha256=digest.hexdigest(),
        scope='Dual-model replay of individual full states only; no complete slice or global claim.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
