"""Bound global move-renaming automorphisms of the visible state graph.

No assumption that a graph automorphism comes from site relabeling.
The root is the solved state; known paired symmetries are transitive
on the 12 goals. Rooted word periods give necessary tests.
"""
from itertools import permutations,product
from math import lcm
from pathlib import Path
import hashlib,json
from model import moves,solved,frames,step,group_actions


def period(p):
    """Least k>0 with solved acted on by p^k equal to solved."""
    seen=set();n=1
    for i in range(60):
        if i in seen:continue
        cyc=[];j=i
        while j not in seen:
            seen.add(j);cyc.append(solved[j]);j=p[j]
        for d in range(1,len(cyc)+1):
            if len(cyc)%d==0 and all(cyc[t]==cyc[(t+d)%len(cyc)] for t in range(len(cyc))):
                n=lcm(n,d);break
    return n


def main():
    # Global commutation is detected at the root for every move pair.
    commute=lambda a,b:step(a,b)==step(b,a)
    for a in moves:
        for b in moves:
            assert commute(a,b)==(step(step(solved,a),b)==step(step(solved,b),a))
    assert len({step(solved,m) for m in moves})==16
    for i,a in enumerate(moves):
        assert [j for j,b in enumerate(moves) if step(step(solved,a),b)==solved]==[i^8]
    cm=[[commute(a,b) for b in moves] for a in moves]
    faces=[p for p in permutations(range(8))
           if all(cm[i][j]==cm[p[i]][p[j]] for i in range(8) for j in range(8))]
    p2=[[period(step(a,b)) for b in moves] for a in moves]
    # Independent direct repeated-action check of the cycle-period formula.
    for i,a in enumerate(moves):
        for j,b in enumerate(moves):
            x=solved
            for k in range(1,p2[i][j]+1):
                x=step(step(x,a),b)
                assert (x==solved)==(k==p2[i][j])
    candidates=[]
    for p in faces:
        for signs in product((0,8),repeat=8):
            f=tuple(p[i]^signs[i] for i in range(8))
            f=f+tuple(x^8 for x in f)
            if all(p2[i][j]==p2[f[i]][f[j]] for i in range(16) for j in range(16)):
                candidates.append(f)
    p3={(i,j,k):period(step(step(moves[i],moves[j]),moves[k]))
        for i,j,k in product(range(16),repeat=3)}
    survivors={f[:8] for f in candidates if all(
        p3[w]==p3[tuple(f[i] for i in w)] for w in p3)}
    known=set();goals=set();pairs=set()
    for p,c in group_actions():
        image=bytes(c[solved[p[i]]] for i in range(60))
        goals.add(image)
        pi=bytes(p.index(i) for i in range(60))
        f=tuple(moves.index(step(pi,step(m,p))) for m in moves[:8])
        pairs.add((image,f))
        if image==solved:known.add(f)
    assert goals==set(frames) and known==survivors
    assert len(pairs)==len(goals)*len(known)
    digest=hashlib.sha256(('\n'.join(''.join(format(x,'x') for x in f)
                                    for f in sorted(survivors))+'\n').encode()).hexdigest()
    report=dict(face_commutation_maps=len(faces),signed_candidates=len(faces)*256,
        pair_period_survivors=len(candidates),triple_period_survivors=len(survivors),
        known_rooted_maps=len(known),goal_images=len(goals),
        global_move_renaming_upper=len(goals)*len(survivors),
        realized_root_move_pairs=len(pairs),survivors_sha256=digest,
        scope='Goal-preserving automorphisms globally permuting the 16 move labels '
              'on the connected reachable visible graph. Vertex-dependent renamings excluded.')
    (Path(__file__).parent/'results/global-checker-root-period-symmetry.json').write_text(
        json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
