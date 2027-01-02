"""Audit archived shared-body shards without trusting the native summary."""
from pathlib import Path
from hashlib import sha256
import gzip,json,sys
import shared_v2 as shared
from single_target import LAYERS,NORMAL,MODEL_SHA,signatures
N=shared.N
def check(b,msg):
    if not b:raise ValueError(msg)
def streamhash(p):
    h=sha256()
    with gzip.open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def audit(root):
    seen={g:[bytearray(N) for _ in range(3)] for g in shared.GROUPS}
    hits={g:{} for g in shared.GROUPS}
    sums={g:[[0,0] for _ in range(3)] for g in shared.GROUPS}
    candidates={g:sha256(shared.candidate(g)).hexdigest() for g in shared.GROUPS}
    receipts=0
    plan=json.loads((root/'plan.json').read_text())
    check((plan['base'],plan['a'],plan['b'],plan['threads'],plan['shards'],plan['model'])==(8,2,3,8,16,MODEL_SHA),'plan')
    check(plan['source']=={n:shared.digest(shared.HERE/n) for n in
          ('multi.cpp','shared.py','driver.py','audit.py')},'plan source')
    check(plan['cases']=={g:{p.name:shared.digest(p) for p in shared.cases(g)}
          for g in shared.GROUPS},'plan cases')
    rp=root/'repair-plan.json'
    if rp.exists():
        repair=json.loads(rp.read_text())
        check(repair['seed_plan']==shared.digest(root/'seed-plan.json'),'seed plan')
        check(repair['source']=={n:shared.digest(shared.HERE/n)
              for n in ('multi_v2.cpp','shared_v2.py','audit_v2.py','seeded_v2.py')},'repair source')
    source={**signatures(),'boundary-b/multi_v2.cpp':shared.digest(shared.HERE/'multi_v2.cpp'),
            'boundary-b/shared_v2.py':shared.digest(shared.HERE/'shared_v2.py')}
    for folder in sorted(root.glob('*/shard-*')):
        m=json.loads((folder/'receipt.json').read_text());g=m['group']
        oldsource={**signatures(),'boundary-b/multi.cpp':shared.digest(shared.HERE/'multi.cpp'),
                   'boundary-b/shared.py':shared.digest(shared.HERE/'shared.py')}
        check(g in seen and m['exit']==0 and m['model']==MODEL_SHA and m['source'] in (source,oldsource),'source')
        check(m['candidate']==candidates[g] and m['cases']=={p.name:shared.digest(p) for p in shared.cases(g)},'inputs')
        for n in ('run.log','run.err'):check(shared.digest(folder/n)==m['files'][n],n)
        check(not (folder/'run.err').read_text(),'native error')
        check(streamhash(folder/'buckets.tsv.gz')==m['files']['buckets.tsv'],'buckets digest')
        base,a,b,threads,mode,first,count,stride,initial=m['config']
        shard=int(folder.name.split('-')[-1])
        check(0<=shard<16 and (base,a,b,threads,mode)==(8,2,3,8,'normal'),'configuration')
        check((first,count)==(shard*(N//16)+min(shard,N%16),N//16+(shard<N%16)),'shard range')
        check(stride==1 and 0<=first< N and first+count<=N and 1<=initial<=7,'range')
        lines=(folder/'run.log').read_text().splitlines()
        check(lines[0].split()==['config',*map(str,m['config'])],'config')
        check(int(next(l.split()[1] for l in lines if l.startswith('setup ')))==48,'variants')
        check([int(l.split()[2]) for l in lines if l.startswith('layer ')]==LAYERS[:base+1],'layers')
        def mass(n):return sum(LAYERS[:base+1])*(1+(NORMAL[n] if n else 0))
        totals=next(l.split() for l in lines if l.startswith('totals '))
        check(list(map(int,totals[1:4]))==[N,48*mass(a),mass(b)],'totals')
        local={}
        for line in lines:
            if line.startswith('meet '):
                k,w=shared.recover(g,line,base,a,b)
                check(initial>>k&1 and k not in local and k not in hits[g],'duplicate hit')
                local[k]=w;hits[g][k]=w
        finish=lines[-1].split();check(finish[0]=='finish','finish')
        rem,done,nl,nr=map(int,finish[1:5])
        check(rem==initial-sum(1<<k for k in local) and (not rem or done==count),'mask')
        local_seen=[bytearray(count) for _ in range(3)];al=ar=0
        with gzip.open(folder/'buckets.tsv.gz','rt') as f:
            for line in f:
                i,k,bl,br,vl,vr=map(int,line.split())
                check(0<=k<3 and initial>>k&1 and first<=i<first+count and not local_seen[k][i-first],'bucket')
                check(bl>=0 and br>=0 and (vl==vr==0 if not bl*br else vl==bl and vr>=br and vr%br==0),'incidence')
                check(not seen[g][k][i],'overlap')
                local_seen[k][i-first]=seen[g][k][i]=1
                sums[g][k][0]+=bl;sums[g][k][1]+=br;al+=vl;ar+=vr
        check((al,ar)==(nl,nr),'visit mass')
        for k in range(3):
            if initial>>k&1 and k not in local:check(all(local_seen[k]),'missing shard bucket')
        receipts+=1
    result={}
    for g in shared.GROUPS:
        result[g]={}
        for k,name in enumerate(shared.GROUPS[g]):
            n=sum(seen[g][k])
            if k in hits[g]:status='witness'
            elif n==N:
                # The target has traversed every bucket. The common configuration
                # is pinned by the driver plan.
                base,a,b=plan['base'],plan['a'],plan['b']
                def mass(x):return sum(LAYERS[:base+1])*(1+(NORMAL[x] if x else 0))
                check(sums[g][k]==[48*mass(a),mass(b)],'global mass')
                status='conditional_exclusion'
            else:status='unknown'
            result[g][name]=dict(status=status,checked=n,declared=sums[g][k])
            if k in hits[g]:result[g][name]['witness']=hits[g][k]
    return dict(shards=receipts,targets=result,
        scope='Native conditional decisions for the six B targets only. Partial ranges and timeouts are unknown.')
if __name__=='__main__':print(json.dumps(audit(Path(sys.argv[1]).resolve()),indent=2))
