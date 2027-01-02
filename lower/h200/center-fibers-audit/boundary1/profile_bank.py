"""Profile the finite boundary bank against the same named reconciliation inputs."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse,gzip,json,sys
HERE=Path(__file__).resolve().parent
H200=HERE.parents[1]
sys.path.insert(0,str(H200))
from global_checker_route import A,End
from model import solved,step

def main(panel,followup):
    candidates={}
    for name in ('subsequence-witnesses.tsv.gz','subsequence-extended-witnesses.tsv.gz'):
        with gzip.open(HERE/name,'rt') as f:
            for line in f:
                rid,x,w=line.split();k=int(rid),bytes.fromhex(x)
                candidates[k]=min(candidates.get(k,99),len(w))
    corners=sorted(step(solved,p)[:24] for p in End(A).core)
    manifest=json.loads((HERE.parent/'four-run-body-panel-manifest.json').read_text())
    bodies={(r['slice'],r['sample']):bytes.fromhex(r['body']) for r in manifest['bodies']}
    old={}
    def match(rid,x,w):
        k=rid,x
        if k in candidates:old[k]=min(old.get(k,99),len(w))
    with gzip.open(H200/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        for l in f:
            rid,x,w=l.split();match(int(rid),bytes.fromhex(x),w)
    for path,compressed in ((panel,True),(followup,False)):
        with (gzip.open(path,'rt') if compressed else path.open()) as f:
            for l in f:
                body,ix,w=l.split();s,n=map(int,body.split('/'))
                match(s,corners[int(ix)]+bodies[s,n],w)
    rows={}
    for (rid,x),cost in candidates.items():
        row=rows.setdefault(rid,dict(candidates=0,new_le21=0,shorter_le21=0,
            new_cost20=0,new_cost21=0,cost_histogram=Counter()))
        row['candidates']+=1
        row['cost_histogram'][cost]+=1
        prev=old.get((rid,x),99)
        if cost<=21 and prev>21:
            row['new_le21']+=1
            if cost in (20,21):row[f'new_cost{cost}']+=1
        elif cost<=21 and cost<prev:row['shorter_le21']+=1
    expected=json.loads((HERE/'reconciliation.json').read_text())
    assert len(candidates)==expected['candidate_states'] and len(old)==expected['overlap_any_cost']
    for field in ('new_le21','shorter_le21'):
        assert sum(row[field] for row in rows.values())==expected['counts'][field]
    for p in (panel,followup):
        assert sha256(p.read_bytes()).hexdigest()==expected['inputs'][p.name]
    return dict(scope='Same named representatives and baseline inputs as reconciliation.json. Costs are witness lengths, not proven distances. No global novelty.',
        totals={k:sum(row[k] for row in rows.values()) for k in ('candidates','new_le21','shorter_le21','new_cost20','new_cost21')},
        slices={str(k):v for k,v in sorted(rows.items())})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--panel',type=Path,required=True);p.add_argument('--followup',type=Path,required=True)
    a=p.parse_args();print(json.dumps(main(a.panel,a.followup),indent=2))
