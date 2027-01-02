"""Independently replay the bounded prefix/triple containment receipts."""
from itertools import product
from hashlib import sha256
from collections import Counter
import gzip,json
from global_checker_short_triple_inventory import inputs,A,B,S,ROOT
from model import moves,play,identity

def parse_word(s):
    return () if s=='-' else tuple(int(c,16) for c in s)

def main():
    frame,heads,states=inputs()
    raw=gzip.decompress((ROOT/'results/global-checker-all-prefix-triple-bridges.tsv.gz').read_bytes())
    rows={}
    margins=Counter()
    for line in raw.decode().splitlines():
        h,i,w,c,b,v,d=line.split()
        y=bytes.fromhex(h); i,c,b,d=map(int,(i,c,b,d))
        w,v=map(parse_word,(w,v))
        assert y not in rows and len(w)==4
        assert any(all(m%8 in board for m in w[1::2]) and
                   all(m%8 in other for m in w[2:3])
                   for board,other in ((A,B),(B,A)))
        assert all(m%8 in B for m in v)
        assert play(states[i],w)==play(states[b],v)==y
        assert bytes(y[j] for j in S[0])==bytes(frame[j] for j in S[0])
        assert c==5+len(heads[i])+len(w) and d==5+len(heads[b])+len(v) and d<=c
        rows[y]=c
        margins[c-d]+=1
    # Literal spelling enumeration, with no full-action deduplication.
    triples=[w for a,b in ((A,B),(B,A))
             for w in product([f+e for f in a for e in (0,8)],
                              [f+e for f in b for e in (0,8)],
                              [f+e for f in a for e in (0,8)])]
    endpoints={}; passes=0
    for i,s in enumerate(states):
        for m in range(16):
            x=play(s,(m,))
            for w in triples:
                y=play(x,w)
                if any(y[j]!=frame[j] for j in S[0]): continue
                passes+=1
                c=5+len(heads[i])+4
                endpoints[y]=min(c,endpoints.get(y,255))
    assert endpoints==rows
    result=dict(literal_candidates=len(states)*16*len(triples),
                literal_projection_passes=passes,distinct_entries=len(rows),
                replayed_bridges=len(rows),margin_histogram=dict(sorted(margins.items())),
                bridge_sha256=sha256(raw).hexdigest(),
                scope='Independent literal enumeration and full-site replay of all containment bridges.')
    (ROOT/'results/global-checker-all-prefix-triple-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
