"""Run a contiguous price-ordered inverse panel audit, with prior and gross masks."""
from global_checker_eight_union import get,put,folder,require,keys,check
from global_checker_four_panel import mappings
from global_checker_complete3 import *
import json,hashlib
def main():
    start=perf_counter()
    bank=folder/'eight-inverse-prices'
    prices=json.loads((bank/'prices.json').read_text())
    order=''.join(r['first'] for r in prices)
    batch=sys.argv[1]
    offset=order.index(batch)
    base=get(folder/'eight-merge16/left.txt.gz')
    require(len(base)==846,'initial')
    left=set(base)
    for m in order[:offset]:
        d=folder/('inverse8-'+m)
        hits=get(d/'gross.tsv.gz')
        require(hits<=base and hits&left==get(d/'added.tsv.gz'),'previous')
        left-=hits
        require(left==get(d/'left.txt.gz'),'previous complement')
    trans=mappings()
    starts={j:[mul(inv(c),mul(solved[:24]+key,inv(p))) for key in keys] for j,(p,c) in trans.items()}
    full={}
    with TemporaryDirectory() as tmp:
        exe=tmp+'/panel'
        subprocess.run(['c++','-O3','-std=c++17','global_checker_complete3.cpp','-o',exe],check=True)
        print('setup',perf_counter()-start,flush=True)
        for price in prices[offset:offset+len(batch)]:
            t=perf_counter()
            m=price['first']
            data=gzip.decompress((bank/(m+'.tsv.gz')).read_bytes())
            require(hashlib.sha256(data).hexdigest()==price['sha256'],'source')
            path=Path(tmp)/'r.tsv'
            path.write_bytes(data)
            result,jobs=trial(exe,True,path,[body(True)]*9,starts)
            setup,scan,products,probes,hits,*_=result.stderr.split()
            require((int(products),int(probes),int(hits))==(price['products'],price['probes'],len(result.stdout.splitlines())),'price')
            out={}
            for line in result.stdout.splitlines():
                i,k,h=line.split()
                if i=='0':continue
                j,pre=jobs[int(k)]
                p,c=trans[j]
                w=pre+[int(a,16) for a in h]
                x=mul(c,mul(play(solved,undo(w)),p))
                require(len(w)<=23 and x[24:]==keys[int(i)-1],'physical')
                if x in base:
                    v=rename(p,w)
                    if x not in out or (len(v),v)<(len(out[x]),out[x]):out[x]=v
            for x,v in out.items():check(x,v)
            d=folder/('inverse8-'+m)
            d.mkdir(exist_ok=True)
            fresh=left&out.keys()
            def emit(xs):return ''.join(x.hex()+'\t'+''.join(format(a,'x') for a in out[x])+'\n' for x in sorted(xs))
            put(d/'gross.tsv.gz',emit(out))
            put(d/'added.tsv.gz',emit(fresh))
            full.update((x,out[x]) for x in fresh)
            left-=fresh
            put(d/'left.txt.gz',''.join(x.hex()+'\n' for x in sorted(left)))
            print(m,scan,hits,len(out),len(fresh),len(left),[sum(x[24:]==k for x in fresh) for k in keys],perf_counter()-t,flush=True)
    Path(sys.argv[2]).write_text(''.join(x.hex()+'\t'+''.join(format(a,'x') for a in full[x])+'\n' for x in sorted(full)))
    print('total',len(full),perf_counter()-start)
if __name__=='__main__':main()
