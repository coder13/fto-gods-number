"""Create a reproducible nearest-body partial ledger or complete-family Lean input."""
from global_checker_panel_family import audit,keys,corners,read,check,require,put,Path,source
from global_checker_reverse3_proof import emit
from hashlib import sha256
import sys,json,gzip
def run(dst,files):
    known,gaps=audit()
    for f in files:
        for x,w in read(f):
            require(x in gaps or x in known,'out of domain')
            check(x,[int(m,16) for m in w])
            if x in gaps:
                known[x]=w
                gaps.remove(x)
    counts=[sum(x[24:]==k for x in gaps) for k in keys]
    i=min(range(len(keys)),key=counts.__getitem__)
    k=keys[i]
    covered=[]
    pending=[]
    for c in sorted(corners):
        x=c+k
        if x in gaps:
            pending.append(sha256(x).hexdigest()+'\t'+x.hex()+'\n')
        else:
            covered.append(x.hex()+'\t'+known[x]+'\n')
    require(len(pending)==counts[i] and len(covered)+len(pending)==11520,'partition')
    dst.mkdir(exist_ok=False)
    rows=''.join(covered)
    todo=''.join(pending)
    put(dst/'verified.tsv.gz',rows)
    (dst/'targets.tsv').write_text(todo)
    info=dict(index=i+1,body=k.hex(),known=len(covered),panel_gaps=counts,
        targets_sha256=sha256(todo.encode()).hexdigest(),verified_uncompressed_sha256=sha256(rows.encode()).hexdigest())
    (dst/'manifest.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info)
    if pending:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'rows.tsv'
            p.write_text(rows)
            emit(p,dst/'Partial.lean')
    else:
        ledger='FTO1 '+k.hex()+'\n'+''.join(known[c+k]+'\n' for c in sorted(corners))
        put(dst/'family.txt.gz',ledger)
        (dst/'Family.lean').write_bytes(source(k,ledger.encode()))
if __name__=='__main__':run(Path(sys.argv[1]),list(map(Path,sys.argv[2:])))
