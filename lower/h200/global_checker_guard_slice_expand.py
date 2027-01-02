"""Bounded physical extensions of the positive selected-slice seeds.

Enumerates trace-normal words of at most four moves, charges every turn,
and transports full states to the 24 selected named slice representatives.
The result is a lower bound on witnessed states, not a slice certificate.
"""
from pathlib import Path
from functools import lru_cache
import json,hashlib,gzip,io,sys
from global_checker_guard_slice_seeds import ROOT,S,inv,transform,key
from model import moves,frames,group_actions,play,undo,step,allow
def main():
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in plan['rows'] for o in r['color_orbits']]
    seeds=json.loads((ROOT/'results/global-checker-guard-slice-seeds.json').read_text())['hits']
    group=group_actions();lookup={}
    for rid,(s,colors) in enumerate(reps):
        d=dict(zip(S[s],colors))
        for gi,(p,c) in enumerate(group):
            t=next(t for t in range(2) if p[S[t][0]] in d)
            k=(t,bytes(c[d[p[i]]] for i in S[t]))
            if k in lookup:assert lookup[k][0]==rid
            else:lookup[k]=(rid,gi)
    found=[{} for _ in reps]; examples={};probes=0
    @lru_cache(None)
    def transport(gi):
        p,c=group[gi];pi,ci=inv(p),inv(c)
        cm=[moves.index(step(inv(pi),step(m,pi))) for m in moves]
        return pi,ci,cm
    def consider(t,solution):
        nonlocal probes
        probes+=1
        for s in range(2):
            hit=lookup.get(key(t,s))
            if hit is None:continue
            rid,gi=hit;pi,ci,cm=transport(gi)
            u=transform(t,pi,ci);assert key(u,reps[rid][0])==reps[rid]
            if u in found[rid]:continue
            w=[cm[m] for m in solution]
            assert len(w)<=21 and play(u,w) in frames
            word=''.join(format(m,'x') for m in w)
            found[rid][u]=word
            if rid not in examples:
                examples[rid]=dict(state=u.hex(),solution=word)
    for seed in seeds:
        t=bytes.fromhex(seed['state']);sol=[int(c,16) for c in seed['solution']]
        assert play(t,sol) in frames
        def visit(t,w,last):
            consider(t,undo(w)+sol)
            if len(w)==min(4,21-len(sol)):return
            for m in range(16):
                if last is None or allow[16*last+m]:
                    visit(step(t,moves[m]),w+[m],m)
        visit(t,[],None)
    digest=hashlib.sha256()
    output=None
    if len(sys.argv)>1:
        raw=open(sys.argv[1],'wb')
        output=io.TextIOWrapper(gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0))
    for rid,rows in enumerate(found):
        for state,word in sorted(rows.items()):
            line=f'{rid}\t{state.hex()}\t{word}\n'
            digest.update(line.encode())
            if output:output.write(line)
    if output:output.close();raw.close()
    return dict(scope='Distinct witnessed full states after bounded extensions and one chosen transporter per hit; no complete slice.',
        max_extension=4,seed_count=len(seeds),state_probes=probes,
        named_slice_counts=[len(x) for x in found],
        total_representative_states=sum(map(len,found)),
        slices_with_witness=sum(bool(x) for x in found),
        receipts_uncompressed_sha256=digest.hexdigest(),examples=examples)
if __name__=='__main__':print(json.dumps(main(),indent=2))
