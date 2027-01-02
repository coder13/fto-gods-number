"""Mixed entry capacity for canonical lists, charging the A lane separately."""
from pathlib import Path
from collections import Counter
from array import array
import hashlib,json,subprocess,sys,tempfile,csv
from global_checker_exit_floor import verify_inputs
from global_checker_exit_priced import trit_sizes

def bound(weights,gaps,prices,cost,short,bank,levels=5):
    demand=sum(w*g for w,g in zip(weights,gaps))
    whole=[];portions=[];bundles=[]
    for i in bank:
        left=cost[i][0];total=0
        for j in range(levels):
            if not left:break
            n=min(left,short[4*i+j]) if j<4 else left
            if not n:continue
            price=prices[j].get(i,0)
            if price:portions.append((price,n))
            total+=price*n
            left-=n
        if total:
            whole.append(total)
            bundles.append((total,cost[i][0]))
    cumulative=0
    for k,x in enumerate(sorted(whole,reverse=True),1):
        cumulative+=x
        if cumulative>=demand:break
    if cumulative<demand:return dict(shortfall=demand-cumulative)
    remaining=demand;tokens=0
    for p,n in sorted(portions,reverse=True):
        take=min(n,(remaining+p-1)//p)
        remaining-=take*p;tokens+=take
        if remaining<=0:break
    assert remaining<=0
    # A whole-list producer also pays for unused tokens. Round capacity
    # per input upwards to keep integer ordering and an optimistic bound.
    scale=1<<24
    need=demand*scale;charged=0
    for rate,n in sorted((((p*scale+n-1)//n,n) for p,n in bundles),reverse=True):
        take=min(n,(need+rate-1)//rate)
        need-=take*rate;charged+=take
        if need<=0:break
    assert need<=0
    return dict(lists=k,before=cumulative-x,demand=demand,through=cumulative,
                tokens=tokens,whole_list_tokens=charged)

def main(root):
    verify_inputs(root)
    inc=root.parent/'jan1-cover'
    for file,digest in [('capacity.cpp','cda84d0926f482e1e2c91fde5c36fb96cedfc54686b134d17f03b0576a7ae38a'),
                        ('input2.txt','dbccb27fe18da294934cb40f07170062b4b75d5797c427e5dabbdd02b11ae9b3')]:
        assert hashlib.sha256((inc/file).read_bytes()).hexdigest()==digest
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'short'
        subprocess.run(['c++','-O3','-std=c++17','-I',inc,Path(__file__).with_name('global_checker_exit_short.cpp'),'-o',exe],check=True)
        with (inc/'input2.txt').open('rb') as src:
            data=subprocess.check_output([exe],stdin=src)
    short=array('Q',data)
    assert len(short)==416888*4
    base=json.loads(Path(__file__).with_name('global_checker_exit_floor.json').read_text())
    with (root/'priority.csv').open() as f:
        r=csv.DictReader(f);targets=[next(r) for _ in range(13)]
    ids=[int(x['id']) for x in targets]
    assert ids==base['ids']
    gaps=[int(x['deficit']) for x in targets]
    cost={i:(n,h) for i,n,h in (map(int,l.split()) for l in (root/'all.txt').open())}
    eligible={i for i,(n,h) in cost.items() if n<=32000000 and h<=2}
    sizes=[x for r,x in trit_sizes(range(11,6,-1))]
    assert all(a>=b for line in zip(*sizes) for a,b in zip(line,line[1:]))
    out=dict(short_sha256=hashlib.sha256(data).hexdigest(),directions=[])
    for axis in base['eligible'][:2]:
        weights=axis['weights'];w=dict(zip(ids,weights))
        prices=[Counter() for _ in sizes]
        with (root/'back.csv').open() as f:
            next(f)
            for line in f:
                fields=line.split(',')
                i,d,t=int(fields[0]),int(fields[1]),int(fields[6])
                for price,sz in zip(prices,sizes):price[i]+=w[d]*sz[t]
        out['directions'].append(dict(weights=weights,
            mixed_eligible=bound(weights,gaps,prices,cost,short,eligible,4),
            mixed_unrestricted_size=bound(weights,gaps,prices,cost,short,set(cost),4),
            eligible=bound(weights,gaps,prices,cost,short,eligible),
            unrestricted_size=bound(weights,gaps,prices,cost,short,set(cost))))
    print(json.dumps(out,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]))
