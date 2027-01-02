"""Rebuild the original solved-centre body and emit the universal Lean proof."""
from global_checker_complete3 import *
from audit_rows import corners
from global_family_verify import source
from hashlib import sha256

def run_family():
    original=body(False)[24:]
    known={}
    def add(s,w):
        require(s[24:]==original,'body')
        check(s,w)
        if s not in known:known[s]=w
    for name in ('solutions','extra','inverse-extra','complete-extra','seven/solutions','four/all.hit','four/inverse.hit'):
        n=len(known)
        with gzip.open(folder/(name+'.tsv.gz' if not name.endswith('.hit') else name+'.gz'),'rt') as f:
            for l in f:
                raw,w=l.split()
                s=bytes.fromhex(raw)
                if s[24:]==original:add(s,[int(i,16) for i in w])
        print(name,len(known)-n,len(known))
    gaps=[bytes.fromhex(l) for l in (folder/'four/remaining.txt').read_text().splitlines()]
    index={sha256(s).hexdigest():s for s in gaps}
    require({mul(c,mul(v,p)) for v in gaps for p,c in align(original)}=={x+original for x in corners()}-known.keys(),'residual')
    for l in (folder/'four/direct.tsv').read_text().splitlines():
        key,w=l.split()
        for p,c in align(original):
            add(mul(c,mul(index[key],p)),rename(p,[int(i,16) for i in w]))
    print('verified',len(known))
    require(len(known)==11520,'complete')
    ledger=('FTO1 '+original.hex()+'\n'+''.join(''.join(format(i,'x') for i in known[x+original])+'\n' for x in sorted(corners()))).encode()
    Path(sys.argv[1]).write_bytes(ledger)
    Path(sys.argv[2]).write_bytes(source(original,ledger))
if __name__=='__main__':run_family()
