"""A costed corner/edge certificate with a shared conjugating prefix.

The two loop banks modify disjoint visible pieces and restore the centre
colours at the intermediate configuration. Count their joint action after
transport back, deduplicating exact visible corner/edge pairs.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse, json, time
from model import identity, solved, moves, allow, play, step, undo
from extend23 import check

HERE=Path(__file__).resolve().parent
PAD=bytes(196)
def mul(p,q):return q.translate(p+PAD)
def inv(p):
    a=bytearray(60)
    for i,j in enumerate(p):a[j]=i
    return bytes(a)
def visible(p):return p.translate(solved+PAD)
def read_bank():
    ep=HERE/'edge_kernel_short.json'
    cp=HERE/'results/family-wave/corner-kernel-v5/generators.tsv'
    er=json.loads(ep.read_text())
    ew=[()] + [tuple(int(c,16) for c in r['scramble']) for r in er]
    cw=[()] + [tuple(int(c,16) for c in line.split()[1])
                for line in cp.read_text().splitlines()]
    eb=[(play(identity,w),w) for w in ew]
    cb=[(play(identity,w),w) for w in cw]
    # The other piece class is fixed pointwise. Centres are checked at
    # each intermediate configuration, since their labels repeat.
    assert all(p[:24]==identity[:24] and visible(p)[36:]==solved[36:] for p,w in eb)
    assert all(p[24:36]==identity[24:36] and visible(p)[36:]==solved[36:] for p,w in cb)
    assert len({p[24:36] for p,w in eb})==len(eb)==1625
    assert len({visible(p)[:24] for p,w in cb})==len(cb)==461
    return eb,cb,{str(p.relative_to(HERE)):sha256(p.read_bytes()).hexdigest() for p in (ep,cp)}
def conjugators(depth):
    yield ()
    layer=[()]
    for _ in range(depth):
        nxt=[w+(m,) for w in layer for m in range(16) if not w or allow[16*w[-1]+m]]
        yield from nxt
        layer=nxt
def main(sample_path=None):
    start=time.monotonic()
    eb,cb,hashes=read_bank()
    best={}; baseline=0; rows=[]; samples=[]; total=0
    for g in conjugators(2):
        p=play(identity,g); pi=inv(p); base=visible(p)
        def transported(bank,part):
            result={}
            for a,w in bank:
                if len(w)+2*len(g)>23:continue
                if bytes(base[a[i]] for i in range(36,60))!=base[36:]:continue
                state=visible(mul(mul(p,a),pi))
                assert state[36:]==solved[36:]
                other= slice(0,24) if part=='edge' else slice(24,36)
                assert state[other]==solved[other]
                key=state[24:36] if part=='edge' else state[:24]
                if key not in result or len(w)<len(result[key][0]):result[key]=(w,a)
            return result
        es=transported(eb,'edge'); cs=transported(cb,'corner')
        count=0
        for e,(ew,ep) in es.items():
          for c,(cw,cp) in cs.items():
            cost=2*len(g)+len(ew)+len(cw)
            if cost>23:continue
            count+=1;total+=1
            state=c+e+solved[36:]
            # Independent full-site composition verifies every admitted pair.
            assert visible(mul(mul(mul(p,ep),cp),pi))==state
            key=(c,e)
            if cost<best.get(key,99):
                best[key]=cost
                if count==1 or total%20011==0:
                    word=g+ew+cw+tuple(undo(g))
                    assert play(solved,word)==state
                    assert check(state,undo(word),23)==solved
                    samples.append(dict(state=state.hex(),scramble=''.join(format(m,'x') for m in word)))
        if not g:baseline=len(best)
        rows.append((len(g),len(es),len(cs),count))
    hist=Counter(best.values())
    assert sum(hist.values())==len(best) and len(best)>=baseline
    fibre=11520*239500800
    out=dict(scope='Solved named centres, one shared trace-normal conjugator of length <=2, '
        'one edge-only and one corner-only bank loop, both fixing centre colours at the intermediate state. '
        'Distinct visible corner/edge pairs, fixed frame; no alignment or symmetry expansion.',
        input_sha256=hashes,conjugators=len(rows),baseline_unconjugated=baseline,
        distinct_pairs=len(best),additional=len(best)-baseline,products_with_multiplicity=total,
        duplicate_products=total-len(best),cost_histogram=dict(sorted(hist.items())),
        fixed_center_fibre=fibre,holes=fibre-len(best),fraction=len(best)/fibre,
        conjugators_by_length={str(d):dict(count=sum(r[0]==d for r in rows),
          products=sum(r[3] for r in rows if r[0]==d)) for d in range(3)},
        dual_replayed_samples=len(samples),seconds=round(time.monotonic()-start,3))
    if sample_path:
        sample_path.write_text(json.dumps(samples,separators=(',',':'))+'\n')
        out['sample_sha256']=sha256(sample_path.read_bytes()).hexdigest()
    print(json.dumps(out,indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--samples',type=Path,help='write dual-replayed witness samples')
    main(ap.parse_args().samples)
