"""Check dense increments in price order against the local 846-state complement."""
from global_checker_eight_union import get,folder,require,put,check,json,keys
from global_checker_inverse_audit import read
from pathlib import Path
import sys
def run(src,n,out):
    prices=json.loads((folder/'eight-inverse-prices/prices.json').read_text())
    require(1<=n<=len(prices),'stage count')
    left=get(folder/'eight-merge16/left.txt.gz')
    require(len(left)==846,'baseline')
    fresh={}
    for i,r in enumerate(prices[:n]):
        m=r['first']
        rows={}
        for x,w in read(src/f'new-{m}.tsv'):
            require(x in left and x not in rows,'unowned or duplicate')
            check(x,[int(a,16) for a in w])
            rows[x]=w
        left-=rows.keys()
        if i<8:
            d=folder/('inverse8-'+m)
            require(get(d/'added.tsv.gz')==rows.keys() and get(d/'left.txt.gz')==left,'independent mismatch')
        else:fresh.update(rows)
        print(m,len(rows),len(left))
    external=(src/f'left-{n}.txt').read_text().splitlines()
    require(len(external)==len(left) and {bytes.fromhex(x) for x in external}==left,'published complement')
    out.mkdir(exist_ok=True)
    put(out/'added.tsv.gz',''.join(x.hex()+'\t'+fresh[x]+'\n' for x in sorted(fresh)))
    put(out/'left.txt.gz',''.join(x.hex()+'\n' for x in sorted(left)))
    print('additional',len(fresh),'left by body',[sum(x[24:]==k for x in left) for k in keys])
if __name__=='__main__':run(Path(sys.argv[1]),int(sys.argv[2]),Path(sys.argv[3]))
