"""Freeze directed slices and assign every previously open position once."""
from global_checker_complete3 import *
from global_checker_panel_gaps import keys
import json
def get(p):
    with gzip.open(p,'rt') as f:return {bytes.fromhex(l.split()[0]) for l in f}
def put(p,s):
    data=s.encode()
    if p.exists():require(gzip.decompress(p.read_bytes())==data,'immutable')
    else:p.write_bytes(gzip.compress(data,mtime=0))
def main():
    m,prev,source,hits=sys.argv[1:]
    d=folder/('eight'+m)
    prior=get(folder/('eight'+prev)/'left.txt.gz')
    base=get(folder/'four/splice-left.txt.gz')
    routes=Path(source).read_text()
    for l in routes.splitlines():
        _,j,n,w=l.split()
        require(w.startswith(m.removeprefix("inv")) and int(n)==8 and int(j)<12,'slice')
    raw=Path(hits).read_text()
    rows={}
    for l in raw.splitlines():
        s,w=l.split()
        x=bytes.fromhex(s)
        require(x in base and x not in rows,'key')
        check(x,[int(a,16) for a in w])
        rows[x]=l
    left=prior-rows.keys()
    new=prior-left
    info=dict(direction='inverse' if m.startswith('inv') else 'forward',first=m.removeprefix('inv'),prior=prev,base=len(base),before=len(prior),
        routes=len(routes.splitlines()),standalone=len(rows),overlap=len(rows)-len(new),
        fresh=len(new),untouched=len(base)-len(rows),remaining=len(left),
        per_body_left=[sum(x[24:]==k for x in left) for k in keys])
    print(info)
    d.mkdir(exist_ok=True)
    put(d/'routes.tsv.gz',routes)
    put(d/'standalone.tsv.gz',raw)
    put(d/'added.tsv.gz',''.join(rows[x]+'\n' for x in sorted(new)))
    put(d/'left.txt.gz',''.join(x.hex()+'\n' for x in sorted(left)))
    p=d/'summary.json'
    if p.exists():require(json.loads(p.read_text())==info,'prior changed')
    else:p.write_text(json.dumps(info,indent=2)+'\n')
if __name__=='__main__':main()
