"""Verify archived boundary1 shards without trusting the orchestration summary."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from single_target import N,LAYERS,NORMAL,read_case,variants,check_solution,signatures

def digest(b):return sha256(b).hexdigest()
def main():
    name,target,word,_=read_case(HERE/'case.tsv')
    nv=len(variants(target))
    expected=json.loads((HERE/'sample-receipt.json').read_text())['source']
    assert expected==signatures()
    seen=bytearray(N);totals=Counter();shards=[]
    for path in sorted((HERE/'shards').glob('*/timing.json')):
        root=path.parent
        r=json.loads((root/'receipt.json').read_text())
        assert r['source']==expected and r['model']
        base,a,b,threads,mode,first,count,stride=r['config']
        assert (base,a,b,threads,mode,stride)==(8,2,3,2,'normal',1)
        assert r['result']['target']==target.hex() and r['result']['images']==nv
        assert r['result']['depth']==21
        for n in ('run.log','run.err','run.exit'):
            assert digest((root/n).read_bytes())==r['files'][n]
        assert (root/'run.exit').read_text().strip()=='0'
        assert not (root/'run.err').read_bytes()
        raw=gzip.decompress((root/'buckets.tsv.gz').read_bytes())
        assert digest(raw)==r['files']['buckets.tsv']
        sums=Counter();rows=0
        for line in raw.splitlines():
            i,m,q,l,rr,_=line.split();i,m,q,l,rr=map(int,(i,m,q,l,rr))
            assert first<=i<first+count and not seen[i]
            seen[i]=1;rows+=1
            assert min(m,q,l,rr)>=0
            if m*q:assert l==m and rr>=q and rr%q==0
            else:assert l==rr==0
            sums.update(declared_left=m,declared_right=q,left=l,right=rr)
        result=r['result']
        assert rows==result['completed']
        assert all(sums[k]==result[k] for k in sums)
        if result['status']=='witness':
            w=[int(c,16) for c in result['solution']]
            check_solution(HERE/'case.tsv',w,21)
            return dict(status='witness',shard=root.name,solution=result['solution'],
                        verified_buckets=sum(seen))
        assert result['status']=='partial' and rows==count
        last=(root/'run.log').read_text().splitlines()[-1].split()
        assert last[:2]==['finish','disjoint'] and list(map(int,last[2:5]))==[rows,sums['left'],sums['right']]
        totals.update(sums);shards.append(root.name)
    n=sum(seen)
    full=n==N
    if full:
        mass=lambda d:sum(LAYERS[:9])*(1+NORMAL[d])
        assert (totals['declared_left'],totals['declared_right'])==(nv*mass(2),mass(3))
    return dict(status='conditional_exclusion' if full else 'partial',
                target=name,depth=21,orientations=nv,verified_buckets=n,
                total_buckets=N,shards=shards,totals=dict(totals))
if __name__=='__main__':
    print(json.dumps(main(),indent=2))
