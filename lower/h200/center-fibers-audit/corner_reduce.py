"""Improve corner-only certificates by commuting opposite turns and cancelling."""
import argparse
from collections import Counter
import gzip
import heapq
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model import allow, group_actions, identity, moves, play, step, solved, undo

OPP = (7,6,3,2,5,4,1,0)
PAIR = tuple(min(i,OPP[i]) for i in range(8))
assert all(step(moves[i],moves[OPP[i]]) == step(moves[OPP[i]],moves[i]) for i in range(8))


def reduce_word(w):
    # A stack of runs on opposite faces. Each face has order three.
    blocks = []
    for m in w:
        f, power = m%8, 1 if m<8 else 2
        k = PAIR[f]
        if not blocks or blocks[-1][0] != k:
            blocks.append((k,{}))
        d = blocks[-1][1]
        d[f] = (d.get(f,0)+power)%3
        if d[f] == 0: del d[f]
        if not d: blocks.pop()
    return tuple(f if n==1 else f+8 for _,d in blocks for f,n in sorted(d.items()))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--certificate',type=Path,help='write a fresh gzip certificate')
    args=ap.parse_args()
    if args.certificate: assert not args.certificate.exists()
    rows = json.loads((HERE/'corner-join-bank.json').read_text())
    rows += json.loads((HERE/'corner-join13-bank.json').read_text())
    rows += json.loads((HERE/'corner-join14-bank.json').read_text())
    bank = {}
    for row in rows:
        w=tuple(int(c,16) for c in row['word'])
        p=play(identity,w)[:24]
        if p!=identity[:24] and len(w)<len(bank.get(p,(0,)*99)):
            bank[p]=w
    initial=list(bank.values())
    original = list(bank.items())
    improvements = {}
    for p,u in original:
        table = p + bytes(232)
        for q,v in original:
            w = reduce_word(u+v)
            if len(w)>23: continue
            r = q.translate(table)
            old = bank.get(r)
            if r != identity[:24] and (old is None or len(w)<len(old)):
                bank[r] = w
                improvements[r] = w
    for p,w in improvements.items():
        assert play(identity,w)[:24] == p
        assert play(solved,w)[24:] == solved[24:]
    # Every state of cost <=23 is either a bank word or a concatenation.
    # The shortest available primitive costs >=9, so at most two can fit.
    # This computes the exact closure up to 23 for this expanded alphabet.
    best = {identity[:24]:(0,())}
    for p,w in bank.items():
        if len(w)<best.get(p,(24,()))[0]: best[p]=(len(w),w)
    small = [(p,w) for p,w in bank.items() if len(w)<=14]
    assert min(map(len,bank.values())) >= 9
    for p,u in small:
        table = p+bytes(232)
        for q,v in small:
            cost=len(u)+len(v)
            if cost>23:continue
            r=q.translate(table)
            if cost<best.get(r,(24,()))[0]:best[r]=(cost,u+v)
    before_lift = len(best)
    # A further primitive on either end can close some remaining holes.
    # This is a bounded search, not a shortest-path claim for the full group.
    expanded = list(bank.items())
    lifted = {}
    for p,u in expanded:
        tp = p+bytes(232)
        for q,v in original:
            tq = q+bytes(232)
            for r,word in ((q.translate(tp),u+v),(p.translate(tq),v+u)):
                if r in best or r in lifted: continue
                w=reduce_word(word)
                if len(w)<=23: lifted[r]=w
    for p,w in lifted.items(): best[p]=(len(w),w)
    before_symmetry = len(best)
    symmetries = []
    for p,c in group_actions():
        if step(c,step(solved,p)) != solved: continue
        inv = bytes(p.index(i) for i in range(60))
        turns = tuple(moves.index(step(inv,step(m,p))) for m in moves)
        symmetries.append((p[:24], inv[:24], turns))
    assert len(symmetries)==48
    for r,(d,w) in list(best.items()):
        for p,inv,turns in symmetries:
            # Conjugation of the site action by a solved-state symmetry.
            t = r.translate(inv+bytes(232))
            q = p.translate(t+bytes(232))
            if d < best.get(q,(24,()))[0]:
                best[q] = (d,tuple(turns[m] for m in w))
    before_conjugation = len(best)
    # Conjugate a corner-only loop by a face turn when its action still
    # fixes the visible body. Preserve the full site action for this test.
    setups = []
    for a in range(16):
        for b in range(16):
            if not allow[16*a+b]: continue
            g=play(identity,(a,b))
            gi=bytes(g.index(i) for i in range(60))
            setups.append(((a,b),g,gi))
    setups3 = []
    for a in range(16):
        for b in range(16):
            if not allow[16*a+b]: continue
            for c in range(16):
                if not allow[16*b+c]: continue
                g=play(identity,(a,b,c))
                gi=bytes(g.index(i) for i in range(60))
                setups3.append(((a,b,c),g+bytes(196),gi))
    todo = [(d,p) for p,(d,w) in best.items()]
    heapq.heapify(todo)
    while todo:
        d,p = heapq.heappop(todo)
        if best[p][0]!=d: continue
        w=best[p][1]
        invp=bytes(p.index(i) for i in range(24))
        if d<best.get(invp,(24,()))[0]:
            best[invp]=(d,tuple(undo(w)))
            heapq.heappush(todo,(d,invp))
        if d<=14:
            table=p+bytes(232)
            for q,(e,v) in list(best.items()):
                if d+e>23: continue
                r=q.translate(table)
                if d+e<best.get(r,(24,()))[0]:
                    best[r]=(d+e,tuple(w)+tuple(v))
                    heapq.heappush(todo,(d+e,r))
        for sp,si,turns in symmetries:
            t=p.translate(si+bytes(232))
            q=sp.translate(t+bytes(232))
            if d<best.get(q,(24,()))[0]:
                best[q]=(d,tuple(turns[m] for m in w))
                heapq.heappush(todo,(d,q))
        full=play(identity,w)
        for m in range(16):
            t=step(step(moves[m],full),moves[m^8])
            if step(solved,t)[24:]!=solved[24:]: continue
            q=t[:24]
            if best.get(q,(24,()))[0]<=max(0,d-2): continue
            v=reduce_word((m,)+tuple(w)+(m^8,))
            nd=len(v)
            if nd<best.get(q,(24,()))[0]:
                assert play(identity,v)==t
                best[q]=(nd,v)
                heapq.heappush(todo,(nd,q))
        if d<=19:
            for setup,g,gi in setups:
                t=step(g,step(full,gi))
                if step(solved,t)[24:]!=solved[24:]: continue
                q=t[:24]
                if best.get(q,(24,()))[0]<=max(0,d-4): continue
                v=reduce_word(setup+tuple(w)+tuple(undo(setup)))
                nd=len(v)
                if nd<best.get(q,(24,()))[0]:
                    assert play(identity,v)==t
                    best[q]=(nd,v)
                    heapq.heappush(todo,(nd,q))
        if d<=17:
            for setup,g,gi in setups3:
                t=gi.translate(full.translate(g)+bytes(196))
                q=t[:24]
                if best.get(q,(24,()))[0]<=d+6: continue
                if step(solved,t)[24:]!=solved[24:]: continue
                v=reduce_word(setup+tuple(w)+tuple(undo(setup)))
                nd=len(v)
                if nd<best.get(q,(24,()))[0]:
                    assert play(identity,v)==t
                    best[q]=(nd,v)
                    heapq.heappush(todo,(nd,q))
    before_targeted=len(best)
    generators=[play(identity,u)[:24] for u in initial if u]
    group={identity[:24]}
    queue=[identity[:24]]
    for p in queue:
        t=p+bytes(232)
        for q in generators:
            r=q.translate(t)
            if r not in group: group.add(r); queue.append(r)
    assert len(group)==11520
    for _ in range(3):
        added=0
        for r in sorted(group-set(best)):
            for p,(d,u) in list(best.items()):
                inv=bytes(p.index(i) for i in range(24))
                q=r.translate(inv+bytes(232))
                if q not in best: continue
                e,v=best[q]
                if d+e>30: continue
                w=reduce_word(tuple(u)+tuple(v))
                if len(w)<=23:
                    assert play(identity,w)[:24]==r
                    assert play(solved,w)[24:]==solved[24:]
                    best[r]=(len(w),w)
                    added+=1
                    break
        if not added: break
    for p,(d,w) in best.items():
        assert len(w)==d and play(identity,w)[:24]==p
        assert play(solved,w)[24:]==solved[24:]
    if args.certificate:
        entries={bytes(solved[i] for i in p).hex(): ''.join(format(m,'x') for m in undo(w))
                 for p,(d,w) in best.items()}
        assert len(entries)==len(best)
        missing=sorted(bytes(solved[i] for i in p).hex() for p in group-set(best))
        obj=dict(format='FTO corner-only correction v1',
                 convention='Keys are 24 visible corner sites in model.py order. Words solve the state with all edges and centres in the solved frame.',
                 solutions=dict(sorted(entries.items())),uncovered=missing)
        raw=(json.dumps(obj,separators=(',',':'))+'\n').encode()
        with args.certificate.open('xb') as f:
            with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z: z.write(raw)
    print(json.dumps(dict(initial_macros=len(initial),expanded_macros=len(bank),
        improved_or_new=len(improvements), before_lift=before_lift,
        extra_lifted=len(lifted), before_symmetry=before_symmetry, before_conjugation=before_conjugation, before_targeted=before_targeted, states_within_23=len(best),
        upper_bound_histogram=dict(sorted(Counter(d for d,w in best.values()).items())),
        scope='Constructive corner-only certificates, edges and centers solved. No lower bound on other states.'
    ),indent=2))


if __name__ == '__main__':
    main()
