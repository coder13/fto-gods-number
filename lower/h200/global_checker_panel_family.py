"""Replay additional state/solution TSVs and emit only complete family proofs."""
from global_checker_inverse_audit import audit,read,keys,check,require,corners,put
from global_family_verify import source
from pathlib import Path
import sys
def assemble(known,gaps,dst):
    dst.mkdir(exist_ok=True)
    for i,k in enumerate(keys,1):
        missing=sorted(x for x in gaps if x[24:]==k)
        if missing:
            (dst/f'left{i}.txt').write_text(''.join(x.hex()+'\n' for x in missing))
            continue
        ledger='FTO1 '+k.hex()+'\n'+''.join(known[c+k]+'\n' for c in sorted(corners))
        put(dst/f'body{i}.txt.gz',ledger)
        (dst/f'Body{i}.lean').write_bytes(source(k,ledger.encode()))
if __name__=='__main__':
    known,gaps=audit()
    for path in sys.argv[2:]:
        n=len(gaps)
        for x,w in read(Path(path)):
            require(x in known or x in gaps,'outside panel')
            check(x,[int(a,16) for a in w])
            if x in gaps:
                known[x]=w
                gaps.remove(x)
        print(path,n-len(gaps),'new')
    assemble(known,gaps,Path(sys.argv[1]))
