"""Select shards by shortest, then face-first lexicographic, solution in a corner orbit."""
from model import allow, identity, moves, play, require, seconds, stabilizer, step
from symmetric import make
from functools import lru_cache


def order(w):
    return len(w), tuple((m%8,m//8) for m in w)


def words(k):
    if not k:
        yield ()
        return
    for w in words(k-1):
        for m in range(16):
            if not w or allow[16*w[-1]+m]:
                yield w+(m,)


@lru_cache(None)
def select(base,k):
    group,first=stabilizer(base)
    require(first==(0,) and 3<=k<=6,'need transitive openings')
    maps=[]
    for p,c in group:
        inv=bytes(p.index(i) for i in identity)
        t=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        require(all(t[m^8]==t[m]^8 for m in range(16)),'turn conjugation')
        maps.append(t)
    # A least shortest solution starts with zero. Its second turn must
    # minimize face-first order under every relabelling fixing zero.
    reps=seconds(base)
    require(all(min((t[m] for t in maps if not t[0]),key=lambda j:order((j,))) in reps
                for m in range(16) if m%8),'pair order')
    paths=[(0,b)+tail for b in reps for tail in words(k-2)]
    # Include shorter replacements. Index exact site permutations, even
    # for corner sites whose sticker colours coincide in a given start.
    best={identity:()}
    for d in range(1,k+1):
        for w in words(d-1):
            if w and not allow[w[0]]:
                continue
            v=(0,)+w
            row=play(identity,v)
            if row not in best or order(v)<order(best[row]):
                best[row]=v
    kept=[]
    for i,w in enumerate(paths):
        if not allow[16*w[1]+w[2]]:
            continue
        # If t(w) can be replaced by an earlier word u, transforming
        # the entire solve and replacing the prefix contradicts minimality.
        for t in maps:
            v=tuple(t[m] for m in w)
            u=best.get(play(identity,v))
            if u is not None and order(u)<order(w):
                break
        else:
            kept.append(i)
    return tuple(kept)


if __name__=='__main__':
    from run import ways
    base=make()
    for k in range(3,6):
        keep=select(base,k)
        n=len(seconds(base))*ways(-1,k-2)
        tails=list(words(k-2))
        cost=sum(ways(tails[i%len(tails)][-1],12-k) for i in keep)
        print(k,len(keep),n,cost,cost/(6*ways(-1,10)),flush=True)


@lru_cache(None)
def checked(base,k):
    """Independent certificate by enumerating all words after move zero.

    For each first-zero prefix consider every transformed prefix also
    starting with zero. A shortest, face-lex least solution over the
    whole orbit cannot have a non-minimal prefix. Include shard zero
    unconditionally for the engine's short hits.
    """
    from itertools import product
    require(3<=k<=4,'audit supports 3 or 4 turns')
    group,first=stabilizer(base)
    require(first==(0,),'nontransitive')
    transforms=[]
    for p,_ in group:
        inv=bytes(p.index(i) for i in identity)
        transforms.append((p,inv))
    best={}
    for d in range(k+1):
        for tail in product(range(16),repeat=max(0,d-1)):
            w=(0,)+tail if d else ()
            x=play(identity,w)
            if x not in best or order(w)<order(best[x]):
                best[x]=w
    paths=[(0,b)+tail for b in seconds(base) for tail in words(k-2)]
    keep=set(select(base,k))|{0}
    retained={paths[i] for i in keep}
    for x,w in best.items():
        if len(w)<k or w in retained:
            continue
        require(any(order(best[y])<order(w) for p,inv in transforms
                    if (y:=step(inv,step(x,p))) in best),'missing minimal prefix')
    return tuple(sorted(keep))
