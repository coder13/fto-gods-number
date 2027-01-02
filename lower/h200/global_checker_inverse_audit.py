"""Independent per-opening set accounting and full reconstruction of the panel."""
from global_checker_panel_splice import load
from global_checker_panel_gaps import corners,keys
from global_checker_eight_union import folder,get,put,require,check,gzip,json
from collections import Counter
from time import perf_counter
def read(path):
    with (gzip.open(path,'rt') if path.suffix=='.gz' else path.open()) as f:
        for line in f:
            raw,w=line.split()
            yield bytes.fromhex(raw),w
def audit(n=8):
    t=perf_counter()
    domain={c+k for k in keys for c in corners}
    gaps,known=load()
    require(domain-known.keys()==gaps and len(domain)==92160,'domain')
    for x,w in read(folder/'four/splice.tsv'):
        require(x in gaps,'splice')
        gaps.remove(x)
        known[x]=w
    for m in [*'03647812fb5ea9dc','inv3']:
        for x,w in read(folder/('eight'+m)/'added.tsv.gz'):
            if x in gaps:
                known[x]=w
                gaps.remove(x)
    require(gaps==get(folder/'eight-merge16/left.txt.gz'),'prior')
    base=set(gaps)
    counts=Counter()
    report=[]
    for r in json.loads((folder/'eight-inverse-prices/prices.json').read_text())[:n]:
        m=r['first']
        d=folder/('inverse8-'+m)
        rows=dict(read(d/'gross.tsv.gz'))
        fresh=rows.keys()&gaps
        require(rows.keys()<=base and {x:rows[x] for x in fresh}==dict(read(d/'added.tsv.gz')),'ownership')
        counts.update(rows.keys())
        for x in fresh:known[x]=rows[x]
        gaps-=fresh
        require(gaps==get(d/'left.txt.gz'),'complement')
        report.append(dict(first=m,gross=len(rows),fresh=len(fresh),left=len(gaps),
                           fresh_by_body=[sum(x[24:]==k for x in fresh) for k in keys]))
    require(domain-known.keys()==gaps and known.keys().isdisjoint(gaps),'partition')
    for x,w in known.items():check(x,[int(a,16) for a in w])
    for r in report:
        r['exclusive']=sum(counts[x]==1 for x in get(folder/('inverse8-'+r['first'])/'gross.tsv.gz'))
    info=dict(steps=report,known=len(known),left=len(gaps),left_by_body=[sum(x[24:]==k for x in gaps) for k in keys],
              multiplicity=dict(sorted(Counter(counts[x] for x in base).items())))
    print(info,perf_counter()-t)
    if __name__=='__main__':(folder/f'inverse8-audit{n}.json').write_text(json.dumps(info,indent=2)+'\n')
    return known,gaps
if __name__=='__main__':audit()
