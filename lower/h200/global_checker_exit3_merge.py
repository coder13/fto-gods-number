"""Merge only actual receipts against verified body gaps."""
from global_checker_complete3 import *
def merge():
    with gzip.open(folder/'remaining.txt.gz','rt') as f:
        gaps={mul(c,mul(bytes.fromhex(l.strip()),p)) for l in f for p,c in align(body(False)[24:])}
    require(len(gaps)==3121,'frozen')
    ledger={}
    for path in sys.argv[2:]:
        old=len(ledger)
        rows=Path(path).read_text().splitlines()
        for line in rows:
            x,w=line.split()
            s=bytes.fromhex(x)
            require(s in gaps,'gap')
            check(s,[int(c,16) for c in w])
            if s not in ledger or (len(w),w)<(len(ledger[s]),ledger[s]):ledger[s]=w
        print(path,'rows',len(rows),'increment',len(ledger)-old)
    left=gaps-ledger.keys()
    reps={min(mul(c,mul(x,p)) for p,c in align(x[24:])) for x in left}
    require(all(mul(c,mul(x,p)) in left for x in left for p,c in align(x[24:])),'symmetry')
    print('new',len(ledger),'left',len(left),'classes',len(reps))
    Path(sys.argv[1]).write_text(''.join(s.hex()+'\t'+ledger[s]+'\n' for s in sorted(ledger)))
    Path(sys.argv[1]+'.gaps').write_text(''.join(s.hex()+'\n' for s in sorted(reps)))
if __name__=='__main__':merge()
