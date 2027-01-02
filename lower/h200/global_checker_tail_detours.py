"""Conjugate a single A turn by other A turns and retain disjoint blocks."""
from itertools import product
from operator import itemgetter
from global_checker_route import A, B_SITES
from model import moves, identity, play, step, undo

def prices(states,trits,routes,volume):
    sites=tuple(range(24,36))+B_SITES
    project=itemgetter(*sites)
    rows=[[project(step(s,t)) for t in trits] for s in states]
    turns=[itemgetter(*(sites.index(m[j]) for j in sites)) for m in moves]
    costs=[[0]*11 for _ in moves]
    for i in (f+d for f in A for d in (0,8)):
        occupied={turns[i](x) for row in rows for x in row}
        sizes=[]
        for f,direction in product(A,(0,8)):
            if f==i%8:continue
            j=f+direction
            w=(j,i,j^8)
            p=play(identity,w)
            assert p[24:36]==moves[i][24:36]
            assert play(p,undo(w))==identity
            transform=itemgetter(*(sites.index(p[z]) for z in sites))
            retained=[]
            novel=set()
            for index,row in enumerate(rows):
                targets=[transform(x) for x in row]
                if index%83==0:
                    for x,y in zip(row,targets):
                        assert y==turns[j^8](turns[i](turns[j](x)))
                if occupied.isdisjoint(targets):
                    retained.append(index)
                    novel.update(targets)
            # Update once per path. Within a path injectivity follows
            # from bijectivity on full states, even for tied projections.
            assert occupied.isdisjoint(novel)
            occupied.update(novel)
            sizes.append(len(retained))
            for d in range(1,9):
                costs[i][d]+=sum(volume[routes[h]][d+2] for h in retained)
        print('detour',i,sizes)
    return costs
