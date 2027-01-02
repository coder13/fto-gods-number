"""Extend a frozen witness ledger by exact body-preserving checkerboard loops."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from heapq import heappop, heappush
from pathlib import Path
import gzip
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import proj
from global_checker_unseamed_three_run import act
from model import frames,play,solved,step,undo
from extend23 import check


def main():
    ends=[End(A),End(B)]
    unit=bytes(range(12))
    assert set(p[:24] for p in ends[0].core)==set(p[:24] for p in ends[1].core)
    for s,e in enumerate(ends):
        assert e.trit[0]==bytes(range(60))
        assert all(p[24:36]==bytes(range(24,36)) for p in e.core)
        assert all(proj(p,S[1-s])==unit for p in e.core)
        assert len({p[24:36] for p in e.trit})==81
    corners=sorted(step(solved,p)[:24] for p in ends[0].core)
    ci={c:i for i,c in enumerate(corners)}
    assert len(ci)==11520
    manifest=json.loads((HERE/'four-run-body-panel-manifest.json').read_text())
    bodies={(r['slice'],r['sample']):bytes.fromhex(r['body']) for r in manifest['bodies']}
    best={k:{} for k in bodies}

    def add(key,ix,w):
        w=tuple(w)
        assert len(w)<=23
        state=corners[ix]+bodies[key]
        assert play(state,w) in frames
        if ix not in best[key] or len(w)<len(best[key][ix]):
            best[key][ix]=w

    with gzip.open(HERE/'four-run-body-panel.tsv.gz','rt') as f:
        for line in f:
            s,n,ix,d,w=line.split()
            assert int(d)==len(w)
            add((int(s),int(n)),int(ix),(int(c,16) for c in w))
    meta=json.loads((HERE.parent/'results/global-checker-five-run-join.json').read_text())
    for r in meta['bodies']:
        s=r['slice']
        with gzip.open(HERE.parent/f'results/global-checker-five-run-s{s}.tsv.gz','rt') as f:
            for line in f:
                fields=line.rstrip('\n').split('\t')
                if fields[1]=='-':continue
                ix,d,_,_,w=fields
                assert int(d)==len(w)
                add((s,r['sample']),int(ix),(int(c,16) for c in w))
    with gzip.open(HERE/'pi-panel-receipts.jsonl.gz','rt') as f:
        receipts=[json.loads(line) for line in f]
    ids={r['id']:r for r in receipts}
    for r in receipts:
        if r['status']!='verified':continue
        key=r['slice'],r['sample']
        assert bytes.fromhex(r['state'])==corners[r['corner']]+bodies[key]
        add(key,r['corner'],(int(c,16) for c in r['word']))
    for source in json.loads((HERE/'pi-panel-extra-witnesses.json').read_text()):
        for r in source['verified']:
            t=ids[r['id']]
            add((t['slice'],t['sample']),t['corner'],(int(c,16) for c in r['word']))
    for r in json.loads((HERE/'pi-window-shortening.json').read_text())['improved_witnesses']:
        t=ids[r['id']]
        add((t['slice'],t['sample']),t['corner'],(int(c,16) for c in r['word']))

    @lru_cache(None)
    def transition(p):
        return tuple(ci[act(c,p)] for c in corners)

    rows=[]
    new=[]
    for key,body in sorted(bodies.items()):
        assert len(set(body[:12]))==12
        state=bytes(24)+body
        gens={}
        stab=[]
        for side,end in enumerate(ends):
            palette=bytes(state[i] for i in S[side])
            indices=[c for c,p in enumerate(end.core) if act(palette,proj(p,S[side]))==palette]
            stab.append(len(indices))
            for c in indices:
                if c==0:continue
                word=tuple(end.path(81*c))
                assert len(word)==end.depth[81*c]
                assert play(state,word)[24:]==body
                p=end.core[c][:24]
                if p not in gens or len(word)<len(gens[p]):gens[p]=word
        # Each retained action has its inverse at the same minimum cost.
        for p,w in gens.items():
            pinv=bytes(p.index(i) for i in range(24))
            assert pinv in gens and len(gens[pinv])==len(w)
        edges=[(transition(p),w) for p,w in gens.items()]
        # The corner action is regular. A single weighted orbit measures the
        # reach and diameter of this fixed-body loop library.
        orbit={ci[solved[:24]]:0}
        oq=[(0,ci[solved[:24]])]
        while oq:
            d,i=heappop(oq)
            if d!=orbit[i]:continue
            for nxt,w in edges:
                j=nxt[i];nd=d+len(w)
                if nd<orbit.get(j,10**9):
                    orbit[j]=nd
                    heappush(oq,(nd,j))
        assert 11520%len(orbit)==0
        initial=best[key]
        dist={i:len(w) for i,w in initial.items()}
        words=dict(initial)
        queue=[(d,i) for i,d in dist.items()]
        from heapq import heapify
        heapify(queue)
        while queue:
            d,i=heappop(queue)
            if dist[i]!=d:continue
            for nxt,w in edges:
                j=nxt[i];nd=d+len(w)
                if nd<=23 and nd<dist.get(j,24):
                    dist[j]=nd
                    words[j]=tuple(undo(w))+words[i]
                    heappush(queue,(nd,j))
        improved=[i for i in dist if dist[i]<len(initial.get(i,range(24)))]
        for i in sorted(improved):
            w=words[i]
            assert len(w)==dist[i]
            check(corners[i]+body,w,23)
            new.append(f'{key[0]}\t{key[1]}\t{i}\t{len(w)}\t'+''.join(format(m,'x') for m in w)+'\n')
        rows.append(dict(slice=key[0],sample=key[1],stabilizers=stab,
            loop_orbit=len(orbit),loop_cosets=11520//len(orbit),
            loop_radius=max(orbit.values()),
            before21=sum(len(w)<=21 for w in initial.values()),
            before23=len(initial),after21=sum(d<=21 for d in dist.values()),
            after23=len(dist),improved=len(improved)))
    raw=''.join(new).encode()
    (HERE/'body-loop-improvements.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    print(json.dumps(dict(rows=rows,improved=len(new),ledger_sha256=sha256(raw).hexdigest(),
        totals={k:sum(r[k] for r in rows) for k in ('before21','before23','after21','after23')},
        scope='Only the 48 frozen bodies and the named input ledgers. '
              'Dijkstra uses single-board actions fixing the complete body. '
              'Each improved witness is dual-replayed. No whole-slice or global novelty claim.'),indent=2))


if __name__=='__main__':
    main()
