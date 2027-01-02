"""Construct exact fixed-frame union of B blocks with short arbitrary entries.

The stored root word plus a shortest B-only tail certifies every member
of the block. No global novelty or coverage outside this family is claimed.
"""
import argparse,gzip,hashlib,json,random
from collections import Counter
from functools import lru_cache
from operator import itemgetter
from pathlib import Path
from time import monotonic
from global_checker_entry_supply import ROOT,POP,H
from global_checker_guard_slice_seeds import S
from global_checker_route import B,End
from global_checker_interleaved_fiber import inv,mul
from model import moves,frames,solved,step,play,undo,allow,identity

OUT=ROOT/'results/global-checker-entry-blocks'

def apply(x,p):return p.translate(x+bytes(256-len(x)))

class Blocks:
    def __init__(self):
        self.end=End(B);e=self.end
        self.cinv=[inv(p) for p in e.core]
        self.cindex={p[:24]:i for i,p in enumerate(e.core)}
        self.tindex={p[24:36]:i for i,p in enumerate(e.trit)}
        self.te=[bytes(v-24 for v in p[24:36]) for p in e.trit]
        self.tpad=[p+bytes(244) for p in self.te]
        assert len(self.cindex)==11520 and len(self.tindex)==81
        assert all(p[24:36]==identity[24:36] for p in e.core)
        assert all(p[:24]==identity[:24] for p in e.trit)

    @lru_cache(maxsize=100000)
    def edge_trit(self,edge):
        tab=edge+bytes(244)
        images=[p.translate(tab) for p in self.te]
        best=min(images)
        assert images.count(best)==1
        return images.index(best)

    def canonical(self,x):
        c=self.end.visible.get(x[:24])
        assert c is not None
        t=self.edge_trit(x[24:36])
        p=mul(self.cinv[c],self.end.trit[t])
        y=apply(x,p)
        assert y[:24]==solved[:24]
        return y,p

    def tail(self,x,y):
        k,p=self.canonical(x);l,q=self.canonical(y)
        assert k==l
        h=mul(p,inv(q))
        c,t=self.cindex[h[:24]],self.tindex[h[24:36]]
        assert mul(self.end.core[c],self.end.trit[t])==h
        w=self.end.path(81*c+t)
        assert apply(x,h)==y and play(x,w)==y
        return w


def targets_and_orbits(end):
    sites=S[0];idx={v:i for i,v in enumerate(sites)}
    colors=sorted({solved[i] for i in sites})
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets=[bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    assert len(targets)==len(set(targets))==24
    # B core fixes S0 pointwise; only its trits act on the palette.
    assert all(all(p[i]==i for i in sites) for p in end.core)
    projections=[bytes(idx[p[i]] for i in sites) for p in end.trit]
    lookup={};sizes=[]
    for sid,z in enumerate(targets):
        assert sorted(z)==sorted(solved[i] for i in sites)
        orbit={bytes(z[i] for i in p) for p in projections}
        assert 81%len(orbit)==0
        sizes.append(H//len(orbit))
        for v in orbit:lookup.setdefault(v,[]).append(sid)
    return targets,lookup,sizes


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--solve',help='reconstruct a word for a 60-site hex state in the ledger')
    ap.add_argument('--depth',type=int,choices=range(0,6),default=5)
    args=ap.parse_args()
    start=monotonic();blocks=Blocks()
    if args.solve:
        x=bytes.fromhex(args.solve);assert len(x)==60
        key,_=blocks.canonical(x)
        with gzip.open(str(OUT)+'-roots.tsv.gz','rt') as f:
            row=next((line.split() for line in f if line.startswith(key.hex()+'\t')),None)
        if row is None:raise SystemExit('No recorded block for this state')
        _,frame,word=row;w=[int(v,16) for v in word] if word!='-' else []
        root=play(frames[int(frame)],w)
        tail=blocks.tail(root,x);solution=undo(w+tail)
        from extend23 import check
        goal=check(x,solution,23)
        print(json.dumps(dict(solution=''.join(format(m,'x') for m in solution),
                              goal_frame=frames.index(goal),length=len(solution))))
        return
    targets,lookup,sizes=targets_and_orbits(blocks.end)
    sites=itemgetter(*S[0]);roots={};bydepth=[set() for _ in range(args.depth+1)]
    counts=Counter()
    # For p a site permutation, p.translate(x padded) computes x.p.
    generators=moves
    def visit(x,word,frame):
        counts['words']+=1
        palette=bytes(sites(x));sids=lookup.get(palette)
        if sids:
            counts['eligible_words']+=1
            key,p=blocks.canonical(x)
            if key not in roots or len(word)<len(roots[key][1]):
                roots[key]=(frame,word)
            for sid in sids:bydepth[len(word)].add((sid,key))
        if len(word)==args.depth:return
        last=word[-1] if word else None
        for m,p in enumerate(generators):
            if last is None or allow[16*last+m]:
                visit(p.translate(x+bytes(196)),word+(m,),frame)
    for frame,f in enumerate(frames):visit(f,(),frame)
    # Each root representative is replayed. The canonical key need not
    # itself lie in the named slice.
    from extend23 import check
    for key,(frame,w) in roots.items():
        x=play(frames[frame],w)
        assert blocks.canonical(x)[0]==key
        check(x,undo(w),args.depth)
    # Independent orbit-invariance and explicit tail controls.
    rng=random.Random(20270102)
    keys=list(roots)
    controls=0
    for key in rng.sample(keys,min(64,len(keys))):
        frame,w=roots[key];x=play(frames[frame],w)
        a=rng.randrange(933120)
        y=play(x,blocks.end.path(a))
        assert blocks.canonical(y)[0]==key
        tail=blocks.tail(x,y)
        assert len(tail)<=11
        check(y,undo(list(w)+tail),23);controls+=1
    cumulative=[set() for _ in targets];rows=[]
    for d,items in enumerate(bydepth):
        for sid,key in items:cumulative[sid].add(key)
        rows.append([dict(slice=sid,blocks=len(keys),states=len(keys)*sizes[sid])
                     for sid,keys in enumerate(cumulative)])
    raw=''.join(key.hex()+'\t'+str(frame)+'\t'+
                (''.join(format(m,'x') for m in w) or '-')+'\n'
                for key,(frame,w) in sorted(roots.items())).encode()
    Path(str(OUT)+'-roots.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    result=dict(prefix_depth=args.depth,goal_frames=len(frames),subgroup_order=H,
        population_per_slice=POP,words=counts['words'],eligible_words=counts['eligible_words'],
        distinct_blocks=len(roots),dual_root_replays=len(roots),dual_tail_controls=controls,
        roots_sha256=hashlib.sha256(raw).hexdigest(),by_depth=rows,
        total_states_by_depth=[sum(r['states'] for r in layer) for layer in rows],
        seconds=round(monotonic()-start,3),
        scope='Exact union within B-only tails of all recorded short prefixes, '
              'per literal named slice, all 12 goal frames. Every root word is '
              'dual-replayed. Other routes and historical overlap are not counted.')
    Path(str(OUT)+'.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('prefix_depth','words','eligible_words',
        'distinct_blocks','dual_root_replays','dual_tail_controls',
        'total_states_by_depth','seconds')},indent=2))

if __name__=='__main__':main()
