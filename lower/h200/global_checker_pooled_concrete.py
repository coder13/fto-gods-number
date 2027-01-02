"""Generate kernel-checkable concrete Lean proofs for acyclic pooled transfers.

The source scramble is independently checked in Lean. Each target uses
the proved transfer and move-symmetry theorems, followed by a kernel-checked
state equality. This does not establish coverage outside the listed targets.
"""
import argparse,gzip,json,sys
from pathlib import Path
from global_checker_pooled_schedule import ROOT,PILOT,digest
from global_checker_body_union import body_keys,corner_key
from global_checker_pooled_closure import decode,encode
from model import (corner_tree,frames,group_actions,literals,GEN,play,step,require)
from extend23 import rename

def packed(s):
    return hex(int.from_bytes(s,'little'))
def word(w):
    return '['+','.join(str(x) for x in w)+']'
def state(s):
    return '(readSite '+packed(s)+')'
def main(report,evidence,out,limit,prior=None):
    sys.path.insert(0,str(PILOT))
    from wave_neighbor_cover import bundles
    from neighbor_transfer import simplify_any
    from extend_gaps import transform
    r=json.loads(report.read_text()); e=json.loads(evidence.read_text())
    require(e['report_sha256']==digest(report.read_bytes()),'report binding')
    proofs=e['proofs'][:limit] if limit else e['proofs']
    require(all(p['round']==1 for p in proofs),'only first-round seeds supported')
    need={p[k] for p in proofs for k in ('source','target')}
    actions=list(group_actions()); native=[(p,c+bytes(196)) for p,c in actions]
    renames=[tuple(rename(p,range(16))) for p,_ in actions]
    corners=sorted(corner_tree()); ci={c:i for i,c in enumerate(corners)}
    gen=literals(GEN); gens=list(zip(gen[:6],gen[6:12]))
    from model import identity
    paths={(identity,identity):()}
    queue=[(identity,identity)]
    for p,c in queue:
        for k,(a,b) in enumerate(gens):
            nxt=(step(p,a),step(b,c))
            if nxt not in paths:
                paths[nxt]=paths[p,c]+(k,);queue.append(nxt)
    require(set(actions)==set(paths),'generator closure')
    bodies={}; known={}
    for folder in bundles(r['stage']):
        parent=folder.parent
        for label,rec in json.loads((folder/'manifest.json').read_text()).items():
            n=int(label)
            if n not in need:continue
            rawbody=bytes.fromhex(rec['body'])
            low,ties=body_keys(rawbody,native);bodies[n]=low;known[n]={}
            def add(i,w):
                ck,_,g=corner_key(corners[i],ties,native)
                v=tuple(renames[g][x] for x in w); k=ci[ck]
                require(len(v)<=23 and play(ck+low,v) in frames,'seed replay')
                old=known[n].get(k)
                if old is None or (len(v),v)<(len(old),old):known[n][k]=v
            if (parent/'selection.json').exists() and (parent/'transferred.tsv').exists():
                for line in (parent/'transferred.tsv').read_text().splitlines():
                    i,w=line.split();add(int(i),decode(w))
                if (parent/'prefill.tsv').exists():
                    hashes={digest(c+rawbody):i for i,c in enumerate(corners)}
                    for line in (parent/'prefill.tsv').read_text().splitlines():
                        h,w=line.split();add(hashes[h],decode(w))
            else:
                raw=gzip.decompress((folder/f'{label}.txt.gz').read_bytes())
                require(digest(raw)==rec['ledger_sha256'],'ledger hash')
                for i,w in enumerate(raw.decode().splitlines()[1:]):add(i,decode(w))
    if prior:
        require(e['closure_sha256']==digest(prior.read_bytes()),'prior binding')
        for row in json.loads(prior.read_text())['proofs']:
            n,k=row['target'],row['corner']
            if n in known:known[n][k]=decode(row['scramble'])
    suffix='Two' if prior else ''
    namespace=f'Fto.Lower.PooledConcrete{suffix}{r["stage"]}'
    lines=['import Fto.Lower.PooledPhysical',f'namespace {namespace}',
           'open Fto','set_option maxHeartbeats 8000000','set_option maxRecDepth 8192']
    for j,p in enumerate(proofs):
        n,i=p['source'],p['source_corner']
        moves=p.get('moves',[p.get('move')])
        src=corners[i]+bodies[n]; w=known[n][i]; v=w
        transfers=[]
        for m in moves:
            nxt=simplify_any(m,v)
            require(nxt is not None,'transfer')
            transfers.append((m,v,nxt));v=nxt
        t=play(src,moves)
        for g in (p['first_action'],p['stabilizer_action']):
            a,b=actions[g];t=transform(t,a,b)
        target=corners[p['corner']]+bodies[p['target']]
        for g in (p['first_action'],p['stabilizer_action']):
            v=tuple(renames[g][x] for x in v)
        require(t==target and encode(v)==p['scramble'],'target and scramble')
        frame=frames.index(play(src,w))
        acts=paths[actions[p['first_action']]]+paths[actions[p['stabilizer_action']]]
        lines += [f'theorem case{j} : within {state(target)} 23 := by',
            f'  have hg : goal (run {state(src)} {word(w)}) := by',
            f'    refine ⟨{frame}, ?_⟩',
            f'    have hh : ∀ i : Site, run {state(src)} {word(w)} i = Orbit.frame {frame} i := by decide +kernel',
            '    exact funext hh']
        expr=state(src)
        for q,(m,old,new) in enumerate(transfers):
            ht=f'ht{q}' if prior else 'ht'
            lines.append(f'  have {ht} : NeighborPrefix.transfer {m} {word(old)} = some {word(new)} := by decide +kernel')
            if q+1<len(transfers):
                lines.append(f'  have hg{q} : goal (run {expr} {word(old)}) := by')
                lines.append('    exact hg' if q==0 else f'    exact hgPrev{q-1}')
                lines.append(f'  have hgPrev{q} : goal (run (step {expr} {m}) {word(new)}) := by')
                lines.append(f'    rw [NeighborPrefix.transfer_run {m} {word(old)} {ht}]')
                lines.append(f'    exact hg{q}')
            else:
                gh='hg' if q==0 else f'hgPrev{q-1}'
                lines.append(f'  have h0 := NeighborPrefix.transfer23 {m} {word(old)} {word(new)} {gh} (by decide) {ht}')
            expr=f'(step {expr} {m})'
        for q,k in enumerate(acts):
            lines.append(f'  have h{q+1} := Orbit.preserves {k} h{q}')
        for k in acts:expr=f'(Orbit.act {k} {expr})'
        lines += [f'  have he : {expr} = {state(target)} := by',
                  '    funext i',
                  f'    have hh : ∀ i : Site, {expr} i = {state(target)} i := by decide +kernel',
                  '    exact hh i',f'  rw [he] at h{len(acts)}',
                  f'  exact h{len(acts)}']
    lines += [f'#print axioms case{j}' for j in range(len(proofs))]
    lines += [f'end {namespace}']
    with out.open('x') as f:f.write('\n'.join(lines)+'\n')
    print(f'Generated {len(proofs)} concrete transfer theorems in {out}')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('report',type=Path);p.add_argument('evidence',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--limit',type=int,default=0)
    p.add_argument('--prior-closure',type=Path)
    a=p.parse_args();main(a.report,a.evidence,a.output,a.limit,a.prior_closure)
