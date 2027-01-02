"""Replay the frozen multi-partition evidence without rebuilding the graph."""
from pathlib import Path
from hashlib import sha256
from model import require
from order_six import audit,targets
from six_mixed_witnesses import HITS

ROOT=Path(__file__).resolve().parent/'results/six-multi'
# The controls are deliberately outside the count of new witnesses.
BANK=(
    ('01',27,'e9e27d2608c247ef2b5c997ac5433b5ae348106c29026ef77c5136df8b9d9e66'),
    ('02',50,'1d71c39e9cdf9846d394230564763b200612a061c1e8de571c8533570376fe8c'),
    ('03',91,'c6cab817038344ec30404ec627c9e2f5227a80ae0c9a26b292e61241aebe5c2a'),
)

def samples(q):
    found={}
    for name,n,digest in BANK:
        data=(ROOT/name/'words.tsv').read_bytes()
        require(sha256(data).hexdigest()==digest,'changed multi words')
        words=audit(q,data.decode().splitlines())
        require(len(words)==n and all(len(w)==23 for w in words.values()),'multi count')
        require(not words.keys()&(found.keys()|HITS),'duplicate multi case')
        found.update(words)
    return found

def verify(q):
    from six_multi import verify as verify_batch
    expected=samples(q)
    decoded={}
    for name,n,_ in BANK:
        rows=verify_batch(q,ROOT/name)
        require(len(rows)==n and not decoded.keys()&rows.keys(),'duplicate raw multi row')
        decoded.update(rows)
    require(decoded==expected,'raw multi mismatch')
    return expected

if __name__=='__main__':
    print('verified multi',len(verify(targets())))
