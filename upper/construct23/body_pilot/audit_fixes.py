"""Reconcile six external timeout repairs with exact live full-state witnesses."""
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent),str(HERE.parents[2]/'lower/h200')]
from short_receipts import play,frames
from extend23 import check
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return dict(l.split() for l in p.read_text().splitlines())
def main():
    p=HERE/'body6576'
    targets=read(p/'targets.tsv')
    banks={name:read(p/name) for name in ('reused.tsv','words.tsv','retry15.tsv','retry90.tsv') if (p/name).exists()}
    rows=[]
    for line in (HERE/'timeout-fixes.tsv').read_text().splitlines():
        k,raw,w=line.split();s=bytes.fromhex(raw)
        assert sha(s)==k and targets[k]==raw
        word=tuple(int(c,16) for c in w)
        assert len(word)<=23 and play(s,word) in frames
        check(s,word)
        hits=[name for name,bank in banks.items() if k in bank]
        assert len(hits)<=1
        for name in hits:
            v=tuple(int(c,16) for c in banks[name][k])
            assert len(v)<=23 and play(s,v) in frames
            check(s,v)
        rows.append(dict(id=k,external_length=len(w),direct_stage=hits[0] if hits else None))
    assert len(rows)==6
    print(json.dumps(dict(source_sha256=sha((HERE/'timeout-fixes.tsv').read_bytes()),
      scope='exact raw-state comparison against present direct body6576 banks',
      external=6,already_direct=sum(r['direct_stage'] is not None for r in rows),
      incremental=sum(r['direct_stage'] is None for r in rows),records=rows),indent=2))
if __name__=='__main__':main()
