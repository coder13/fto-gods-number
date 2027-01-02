"""Read-only audit of the compressed ledgers and bounded solver receipts."""
from pathlib import Path
from collections import Counter
import hashlib,gzip,json,sys
from prepare import A,End,targets,step,solved
from extend23 import check
def decode(code):return [int(m,16) for m in code]
def runs(w):return 1+sum((a%8 in A)!=(b%8 in A) for a,b in zip(w,w[1:]))
def read(path,meta,body,limit):
    raw=gzip.decompress(Path(path).read_bytes())
    assert hashlib.sha256(raw).hexdigest()==meta['ledger_sha256']
    assert meta['body']==body.hex()
    entries=raw.decode().splitlines()
    assert len(entries)==11520
    found={}
    for ix,entry in enumerate(entries):
        k,d,*word=entry.split()
        assert int(k)==ix
        if d=='-':
            assert not word
            continue
        assert len(word)==1
        w=decode(word[0])
        assert len(w)==int(d) and runs(w)<=limit
        check(corners[ix]+body,w,23)
        found[ix]=w
    assert len(found)==meta['dual_replayed']
    assert dict(Counter(map(lambda w:str(len(w)),found.values())))==meta['cost_hist']
    return found
if __name__=='__main__':
    corners=sorted(step(solved,p)[:24] for p in End(A).core)
    assert len(set(corners))==11520
    six=json.loads(Path('six.json').read_text())
    ext=json.loads(Path('extended.json').read_text())
    receipts=[json.loads(l) for f in sys.argv[1:] for l in Path(f).read_text().splitlines()]
    if receipts:
        assert len(receipts)==408==len({(r['name'],r['index']) for r in receipts})
    stats=[]
    for row,(name,target,cap) in enumerate(list(targets())[:2]):
        body=target[24:]
        a=read('coverage-'+name+'.tsv.gz',six[row],body,6)
        b=read('extension-'+name+'.tsv.gz',ext[row],body,7)
        assert all(len(b[ix])<=len(w) for ix,w in a.items())
        new=b.keys()-a.keys()
        for ix in new:
            w=b[ix]
            assert runs(w)==7 and (w[0]%8 in A)!=(w[1]%8 in A)
        gaps=set(range(11520))-b.keys()
        rs=[r for r in receipts if r['name']==name]
        if receipts:assert gaps=={r['index'] for r in rs}
        repaired={}
        for r in rs:
            ix=r['index'];x=corners[ix]+body
            assert x.hex()==r['state'] and r['cap_ms']==2000
            if r['status']=='unknown':
                assert 'word' not in r
                continue
            assert r['status']=='verified'
            w=decode(r['word']);assert len(w)==r['cost']
            check(x,w,23)
            assert runs(w)>=7
            repaired[ix]=w
        stats.append(dict(name=name,six=len(a),union=len(b),new_seven=len(new),
            attempted=len(rs),repaired=len(repaired),residual=sorted(gaps-repaired.keys()),
            total=len(b)+len(repaired),repair_costs=dict(sorted(Counter(map(len,repaired.values())).items())),
            repair_runs=dict(sorted(Counter(map(runs,repaired.values())).items()))))
    print(json.dumps(stats,indent=2))
