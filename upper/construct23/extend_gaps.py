"""Extend individual receipts and check the frozen global gap index."""
from collections import Counter
from operator import itemgetter
from pathlib import Path
import gzip
from short_receipts import ROOT, receipts, identity, moves, play, frames
from model import step
from neighbor_seeds import ACTIONS, TAIL
from model import corner_tree


def transform(x,p,c):
    return bytes(x[j] for j in p).translate(c+TAIL)


def wave_receipts():
    folder=ROOT/'lower/h200/results/family-wave'
    with gzip.open(folder/'batch/hits.tsv.gz','rt') as f:
        for line in f:
            raw,w=line.split()
            yield bytes.fromhex(raw),tuple(int(m,16) for m in w)
    with (folder/'shared-evidence.tsv').open() as f:
        for line in f:
            _,raw,w=line.split()
            yield bytes.fromhex(raw),tuple(int(m,16) for m in w)


def cascade_receipts():
    here=Path(__file__).resolve().parent
    corners=sorted(corner_tree())
    rows=[line.split() for line in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]
    for name in ('extend_gaps.tsv','wave_gaps.tsv'):
        for line in (here/name).open():
            row,i,w=line.split()
            yield corners[int(i)]+bytes.fromhex(rows[int(row)][0]),tuple(int(m,16) for m in w)


def main(depth=4, wave=False, cascade=False, splice=False, propagate=False):
    corners=sorted(corner_tree())
    ci={c:i for i,c in enumerate(corners)}
    rows=[]
    bodies={}
    for row,line in enumerate((ROOT/'lower/h200/results/global-return-gaps.tsv').open()):
        raw,order,n,*ids=line.split()
        body=bytes.fromhex(raw)
        rows.append((body,set(map(int,ids))))
        for p,c in ACTIONS:
            oriented=bytes(c[body[j-24]] for j in p[24:])
            if oriented not in bodies:
                ip=tuple(p.index(j) for j in range(60))
                ic=bytes(c.index(j) for j in range(60))+TAIL
                bodies[oriented]=(row,ip,ic)
    getters=[itemgetter(*m) for m in moves]
    found={}
    counts=Counter()
    stabs={}
    renames={}

    def record(x,sol,row,ip,ic):
        original=bytes(x[j] for j in ip).translate(ic)
        body,missing=rows[row]
        assert original[24:]==body
        if row not in stabs:
            stabs[row]=[(p,c) for p,c in ACTIONS
                        if bytes(c[body[j-24]] for j in p[24:])==body]
        # Stabilizer maps the recovered corner to its least index.
        i,p,c=min((ci[bytes(c[original[j]] for j in p[:24])],p,c)
                  for p,c in stabs[row])
        if i not in missing or ((row,i) in found and (not cascade or len(found[row,i])<=len(sol))): return
        # Transport x's solution back to the canonical body, then to
        # the chosen corner representative.
        key=(ip,ic)
        if key not in renames:
            forward_p=tuple(ip.index(j) for j in range(60))
            forward_c=bytes(ic.index(j) for j in range(60))
            inv=bytes(forward_p.index(j) for j in range(60))
            mapping=[moves.index(step(inv,step(m,forward_p))) for m in moves]
            renames[key]=[mapping.index(j) for j in range(16)]
        canon_sol=tuple(renames[key][m] for m in sol)
        key2=(p,c)
        if key2 not in renames:
            inv=bytes(p.index(j) for j in range(60))
            renames[key2]=[moves.index(step(inv,step(m,p))) for m in moves]
        final=tuple(renames[key2][m] for m in canon_sol)
        target=corners[i]+body
        assert len(final)<=23 and play(target,final) in frames
        found[row,i]=''.join(format(m,'x') for m in final)

    def visit(x,back,w,last,left):
        counts['nodes']+=1
        hit=bodies.get(x[24:])
        if hit is not None:
            row,ip,ic=hit
            record(x,back+w,row,ip,ic)
        if not left: return
        for m,get in enumerate(getters):
            if last is not None and m%8==last%8: continue
            visit(bytes(get(x)),(m^8,)+back,w,m,left-1)

    if splice or propagate:
        from two_turn import candidates
        from neighbor_seeds import simplify_neighbor
        here=Path(__file__).resolve().parent
        files=[here/'splice_hits.tsv'] if propagate else sorted(here.glob('*_hits.tsv'))
        for file in files:
            if file.name in ('splice_hits.tsv','propagate_hits.tsv') and not propagate: continue
            for line in file.open():
                row,i,w=line.split()
                s=corners[int(i)]+rows[int(row)][0]
                w=tuple(int(m,16) for m in w)
                assert play(s,w) in frames
                counts['sources']+=1
                for m in range(16):
                    v=simplify_neighbor(m,w,True)
                    if v is not None:
                        x=play(s,(m,))
                        assert play(x,v) in frames
                        visit(x,(),tuple(v),None,0)
                for a,b,v in candidates(w[:3],len(w)):
                    x=play(s,(b^8,a^8))
                    sol=v+w[3:]
                    assert play(x,sol) in frames
                    visit(x,(),sol,None,0)
                    if depth>=3:
                        for m in range(16):
                            out=simplify_neighbor(m,sol,True)
                            if out is not None:
                                y=play(x,(m,))
                                assert play(y,out) in frames
                                visit(y,(),tuple(out),None,0)
    else:
        for s,w in (cascade_receipts() if cascade else wave_receipts() if wave else receipts()):
            if not 0<=len(w)<=23: continue
            assert play(s,w) in frames
            counts['sources']+=1
            visit(s,(),w,None,min(depth,23-len(w)))
    families=Counter(row for row,i in found)
    closed=[row for row,n in families.items() if n==len(rows[row][1])]
    print('depth cap',depth,'oriented bodies',len(bodies),dict(counts))
    print('missing orbits filled',len(found),'families touched',len(families),
          'families completed',len(closed))
    for row,n in sorted(families.items()):
        print('family',row,'filled',n,'of',len(rows[row][1]))
    if splice or propagate:
        here=Path(__file__).resolve().parent
        names=['extend_gaps.tsv','wave_gaps.tsv']
        names += [f.name for f in here.glob('*_hits.tsv') if f.name!=('propagate_hits.tsv' if propagate else 'splice_hits.tsv')]
        known={tuple(map(int,line.split()[:2])) for name in names for line in (here/name).open()}
        new=found.keys()-known
        print('splice additional representatives',len(new))
        with (here/('propagate_hits.tsv' if propagate else 'splice_hits.tsv')).open('w') as f:
            for row,i in sorted(new): print(row,i,found[row,i],sep='\t',file=f)
        return found
    if cascade:
        here=Path(__file__).resolve().parent
        known={tuple(map(int,line.split()[:2])) for name in ('extend_gaps.tsv','wave_gaps.tsv')
               for line in (here/name).open()}
        print('cascade additional representatives',len(found.keys()-known))
        return found
    out=Path(__file__).with_name(('wave_direct.tsv' if depth == 0 else 'wave_gaps.tsv') if wave else 'extend_gaps.tsv')
    with out.open('w') as f:
        for (row,i),w in sorted(found.items()):
            print(row,i,w,sep='\t',file=f)
    return found

if __name__=='__main__':
    import sys
    main(int(sys.argv[1]) if len(sys.argv)>1 else 4, '--wave' in sys.argv, '--cascade' in sys.argv, '--splice' in sys.argv, '--propagate' in sys.argv)
