"""Pull the boundary bank back by all actions of length at most two to the frozen panel."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import argparse,gzip,json,sys
HERE=Path(__file__).resolve().parent
H200=HERE.parents[1]
sys.path.insert(0,str(H200))
from model import solved,identity,moves,frames,group_actions,step,play
from global_checker_guard_slice_seeds import S,inv,transform
from global_checker_route import A,End
from inverse_six_test import conjugate
from extend23 import check

def main(panel,followup):
    plan=json.loads((H200/'results/global-checker-guard-selected-slices.json').read_text())
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in plan['rows'] for o in r['color_orbits']]
    group=group_actions(); lookup={}
    for rid,(s,pal) in enumerate(reps):
        d=dict(zip(S[s],pal))
        for gi,(p,c) in enumerate(group):
            t=next(t for t in range(2) if p[S[t][0]] in d)
            k=t,bytes(c[d[p[i]]] for i in S[t])
            assert k not in lookup
            lookup[k]=rid,gi
    bank=defaultdict(dict)
    for name in ('subsequence-witnesses.tsv.gz','subsequence-extended-witnesses.tsv.gz'):
        with gzip.open(HERE/name,'rt') as f:
            for line in f:
                rid,x,w=line.split();x=bytes.fromhex(x)
                d=bank[int(rid),x[24:]]; old=d.get(x[:24])
                if old is None or len(w)<len(old):d[x[:24]]=w
    corners=sorted(step(solved,p)[:24] for p in End(A).core)
    assert len(corners)==11520
    manifest=json.loads((HERE.parent/'four-run-body-panel-manifest.json').read_text())
    bodies={(r['slice'],r['sample']):bytes.fromhex(r['body']) for r in manifest['bodies']}
    baseline={}
    def save(rid,x,cost):
        k=rid,x
        baseline[k]=min(baseline.get(k,99),cost)
    for path,compressed in ((panel,True),(followup,False)):
        with (gzip.open(path,'rt') if compressed else path.open()) as f:
            for line in f:
                body,ix,w=line.split();s,n=map(int,body.split('/'))
                save(s,corners[int(ix)]+bodies[s,n],len(w))
    panel_known=len(baseline)
    panel_bodies={(rid,body) for (rid,_),body in bodies.items()}
    corner_set=set(corners)
    assert panel_known<=len(bodies)*11520
    with gzip.open(H200/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        for line in f:
            rid,x,w=line.split();k=int(rid),bytes.fromhex(x)
            if (k[0],k[1][24:]) in panel_bodies and k[1][:24] in corner_set:save(*k,len(w))
    actions={identity:()}
    for m,p in enumerate(moves):
        actions.setdefault(p,(m,))
    for m,p in enumerate(moves):
        for n,q in enumerate(moves):
            r=step(p,q)
            actions.setdefault(r,(m,n))
    assert len(actions)==225
    # Plant nontrivial one-move transports from the bank into synthetic named
    # targets. The real panel may have no matching body routes.
    controls=0
    for (rid,body),table in sorted(bank.items()):
        for corner,w in sorted(table.items()):
            x=corner+body
            for m in range(16):
                moved=play(x,[m])
                for side in range(2):
                    h=lookup.get((side,bytes(moved[i] for i in S[side])))
                    if h is None:continue
                    _,gi=h;p,c=group[gi];pi,ci=inv(p),inv(c)
                    y=transform(moved,pi,ci)
                    back=conjugate(pi)[m^8]
                    z0=play(y,[back])
                    original_side=reps[rid][0]
                    new_side=next(t for t in range(2) if pi[S[t][0]] in S[original_side])
                    hit=lookup[(new_side,bytes(z0[i] for i in S[new_side]))]
                    rr,gg=hit;assert rr==rid
                    pp,cc=group[gg]
                    assert transform(z0,inv(pp),inv(cc))==x
                    solution=[back]+[conjugate(pp)[int(a,16)] for a in w]
                    check(y,solution,23)
                    controls+=1
                    break
                if controls>=32:break
            if controls>=32:break
        if controls>=32:break
    assert controls==32
    # Retain the best composed witness for each actual panel state.
    improvements={}; touched=set(); matches=routes=0
    for (rid,sample),body in sorted(bodies.items()):
        base=solved[:24]+body
        for perm,word in actions.items():
            moved=step(base,perm)
            for side in range(2):
                hit=lookup.get((side,bytes(moved[i] for i in S[side])))
                if hit is None:continue
                dest,gi=hit;p,c=group[gi];pi,ci=inv(p),inv(c)
                q=bytes(perm[pi[i]] for i in range(60))
                z=bytes(ci[base[q[i]]] for i in range(60))
                assert bytes(z[i] for i in S[reps[dest][0]])==reps[dest][1]
                table=bank.get((dest,z[24:]))
                if not table:continue
                routes+=1
                for ix,corner in enumerate(corners):
                    zc=bytes(ci[corner[q[i]]] for i in range(24))
                    w=table.get(zc)
                    if w is None or len(w)+len(word)>23:continue
                    matches+=1
                    x=corner+body;k=rid,x;touched.add(k)
                    cost=len(w)+len(word)
                    if cost>=baseline.get(k,99):continue
                    if k not in improvements or cost<improvements[k][0]:
                        improvements[k]=(cost,word,gi,w)
    hist=Counter();by_slice=Counter();sha=sha256()
    out=HERE/'panel-pullback-witnesses.tsv.gz'
    with out.open('wb') as file,gzip.GzipFile(fileobj=file,mode='wb',mtime=0) as gz:
        for (rid,x),(cost,word,gi,w) in sorted(improvements.items()):
            cm=conjugate(group[gi][0])
            sol=list(word)+[cm[int(m,16)] for m in w]
            assert len(sol)==cost
            check(x,sol,23)
            hist[cost]+=1;by_slice[rid]+=1
            raw=(f'{rid}\t{x.hex()}\t'+''.join(format(m,'x') for m in sol)+'\n').encode()
            sha.update(raw);gz.write(raw)
    return dict(panel_states=len(bodies)*11520,baseline_known=len(baseline),actions=len(actions),planted_dual_replays=controls,matching_body_routes=routes,
        matching_receipts=matches,distinct_touched=len(touched),improved_states=len(improvements),
        improved_cost_histogram=dict(sorted(hist.items())),improved_by_slice=dict(sorted(by_slice.items())),
        sha256=sha.hexdigest(),inputs={p.name:sha256(p.read_bytes()).hexdigest() for p in (panel,followup)},
        scope='Boundary bank plus ≤2 actions into the frozen 48-body panel. Baseline is panel, its pullbacks and guard witnesses on panel. All improvements dual-replayed. No global novelty or full-slice claim.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--panel',type=Path,required=True);p.add_argument('--followup',type=Path,required=True)
    a=p.parse_args();print(json.dumps(main(a.panel,a.followup),indent=2))
