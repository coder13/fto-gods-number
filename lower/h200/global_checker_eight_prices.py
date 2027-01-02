"""Keep forward projections with exact budgeted route and probe prices."""
from global_checker_complete3 import *
from collections import defaultdict
import hashlib,json
def run():
    rev='--inverse' in sys.argv
    if rev:
        from global_checker_four_panel import mappings
        trans=mappings()
        target=body(False)
    groups=defaultdict(list)
    for l in Path(sys.argv[1]).read_text().splitlines():
        d,j,n,w=l.split()
        require(int(n)==8 and int(d)<=3 and int(j)<12,'coordinates')
        require(all(allow[16*int(a,16)+int(b,16)] for a,b in zip(w[:7],w[1:8])),'normal opening')
        if rev:
            p,c=trans[int(j)]
            v=[int(a,16) for a in w]
            x=mul(c,mul(play(solved,undo(v)),p))
            require(all(x[k]==target[k] for k in list(range(24,36))+list(sites)),'inverse projection')
            require(play(x,rename(p,v)) in frames,'frame')
        groups[w[0]].append(l)
    require(set(groups)==set('012456789abcdef' if rev else '59abcdef'),'missing direction')
    dst=folder/('eight-inverse-prices' if rev else 'eight-prices')
    dst.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        exe=tmp+'/count'
        subprocess.run(['c++','-O3','-std=c++17','global_checker_probe_cost.cpp','-o',exe],check=True)
        report=[]
        for m,lines in sorted(groups.items()):
            require(len(lines)==len(set(lines)),'duplicate')
            data=('\n'.join(lines)+'\n').encode()
            p=Path(tmp)/'routes.tsv'
            p.write_bytes(data)
            start=perf_counter()
            products,probes,alloc,zero=trial(exe,rev,p,estimate=True)
            print(m,len(lines),products,probes,alloc,zero,perf_counter()-start,flush=True)
            frozen=dst/(m+'.tsv.gz')
            if frozen.exists(): require(gzip.decompress(frozen.read_bytes())==data,'frozen')
            else:frozen.write_bytes(gzip.compress(data,mtime=0))
            report.append(dict(first=m,direction='inverse' if rev else 'forward',routes=len(lines),products=products,
                probes=probes,allocations=alloc,over_budget=zero,sha256=hashlib.sha256(data).hexdigest()))
        report.sort(key=lambda r:r['probes'])
        (dst/'prices.json').write_text(json.dumps(report,indent=2)+'\n')
        print('probe order',''.join(r['first'] for r in report))
if __name__=='__main__':
    from model import allow
    run()
