"""Compare two search orders on the same already paid-for 96-shard windows.

Only affects the order of four-turn openings. A score is never evidence of
a solution, a completed shard, or the absence of any shorter solution.
"""
from collections import defaultdict,deque
from functools import lru_cache
from itertools import product
from model import allow,close_corners,require
from run import read,receipt,ways

WINDOW=96


@lru_cache(None)
def layout():
    # Prefix rank is lexicographic within each first-turn representative.
    # Before the Bloom gate, a 23-turn job with radius 11 reaches depth 11.
    rows=[(16*a+b,ways(c,7)) for a,b,c in product(range(16),repeat=3)
          if allow[16*a+b] and allow[16*b+c]]
    require(len(rows)==ways(-1,3),'opening layout')
    return rows


def features(idx):
    first,rank=divmod(idx,len(layout()))
    pair,cost=layout()[rank]
    return (first,pair),cost


def propose(block,values,shallow):
    """Yield one opening at a time, using only the previous observations."""
    groups=defaultdict(deque)
    costs={}
    stems={}
    for idx in block:
        stems[idx],costs[idx]=features(idx)
        groups[stems[idx]].append(idx)
    explore=deque(q[k] for k in range(16) for q in groups.values() if k<len(q))
    # The depth-22 pilots can estimate the yield of the same depth-23 shard.
    initial=deque(sorted((i for i in block if i in shallow),
                         key=lambda i:-shallow[i]/costs[i]))
    seen=defaultdict(lambda:[0,0])
    total=work=0
    left=set(block)
    while left:
        take=None
        if initial:
            take=initial.popleft()
        elif work and (len(block)-len(left))%4:
            # Favor productive three-turn stems, smoothing with two average
            # shards. Every fourth choice explores a different available stem.
            mean=total/work
            best=mean
            for stem,(hits,units) in seen.items():
                q=groups[stem]
                while q and q[0] not in left:
                    q.popleft()
                prior=2*ways(0,7)
                score=(hits+prior*mean)/(units+prior)
                if q and score>best:
                    best=score
                    take=q[0]
        if take is None:
            while explore[0] not in left:
                explore.popleft()
            take=explore.popleft()
        left.remove(take)
        yield take
        hits=values[take]
        seen[stems[take]][0]+=hits
        seen[stems[take]][1]+=costs[take]
        total+=hits
        work+=costs[take]


def work_to_cover(order,found):
    # Cost until the last distinct newly covered orbit in this window.
    seen=set()
    cost=last=0
    for i in order:
        cost+=features(i)[1]
        if found[i]-seen:
            last=cost
            seen.update(found[i])
    return last


class Feedback:
    def __init__(self):
        self.history=defaultdict(lambda:deque(maxlen=32))

    def restore(self,path,bodies,exclude):
        data=read(path)
        require(data['version']=='order-v1','unknown scheduling history')
        seen=set()
        for i,offset,symmetry,a,b in data['rows']:
            require(all(type(v)==int for v in (i,offset,symmetry,a,b))
                    and 31<=i<len(bodies) and i not in exclude and bodies[i][1]==symmetry
                    and 0<=offset<43008 and offset%WINDOW==0 and (i,offset) not in seen
                    and 0<a<=WINDOW*ways(-1,7) and 0<b<=WINDOW*ways(-1,7),
                    'invalid scheduling history')
            seen.add((i,offset))
            self.history[symmetry,offset==0].append((a,b))
        return len(seen)

    def choose(self,key):
        rows=self.history[key]
        # Do not promote a change on one lucky hit. Keep comparing both
        # orders after promotion so later evidence can switch it back.
        return (len(rows)>=6 and sum(b<a for a,b in rows)>len(rows)/2
                and 100*sum(b for a,b in rows)<95*sum(a for a,b in rows))


class Adaptive:
    def __init__(self,ids,order,base,covered,feedback,family,symmetry,shallow):
        self.index={idx:j for j,idx in enumerate(ids)}
        require(len(self.index)==len(ids) and sorted(order)==list(range(len(ids))),
                'expected opening permutation')
        self.sequence=[ids[j] for j in order]
        self.base,self.covered,self.feedback=base,covered,feedback
        self.family,self.symmetry,self.shallow=family,symmetry,shallow

    def observe(self,idx,hits):
        require(idx==self.expected and idx not in self.values,'out-of-order observation')
        self.values[idx]=len(hits)
        rows=set()
        for key in hits:
            if key in self.initial: continue
            if key not in self.orbits:
                orbit=close_corners(self.base,{key})
                label=min(orbit)
                self.orbits.update(dict.fromkeys(orbit,label))
            rows.add(self.orbits[key])
        self.found[idx]=rows
        # The consumer may break as soon as this opening closes the
        # family. Record a full window before it requests another item.
        if len(self.values)==WINDOW:
            block,offset,key,use=self.window
            require(set(self.values)==set(block),'unexpected completed window')
            # Dict insertion order is the actual order of validated hits.
            # Only replay the alternative when the baseline was run.
            alt=list(self.values) if use else list(propose(block,self.values,self.shallow))
            require(sorted(alt)==sorted(block),'invalid shadow order')
            a,b=(work_to_cover(x,self.found) for x in (block,alt))
            if a:
                self.feedback.history[key].append((a,b))
            print('ordering',self.family,offset,'adaptive' if use else 'baseline',
                  a,b,flush=True)

    def __iter__(self):
        for offset in range(0,len(self.sequence),WINDOW):
            block=self.sequence[offset:offset+WINDOW]
            self.values,self.found,self.orbits={},{},{}
            self.initial=set(self.covered)
            key=(self.symmetry,offset==0)
            use=self.feedback.choose(key)
            self.window=block,offset,key,use
            choices=propose(block,self.values,self.shallow) if use else block
            left=set(block)
            for idx in choices:
                require(idx in left,'unexpected opening')
                left.remove(idx)
                self.expected=idx
                yield self.index[idx]
                require(idx in self.values,'missing observation')
            require(not left,'omitted opening')


def prepare(ids,order,base,covered,feedback,family,symmetry,pilots,seed,*,shallow=None):
    if shallow is not None:
        require(set(shallow)==(pilots[22][0] if 22 in pilots else set()),'pilot observations')
    else:
        shallow={}
    if not shallow and 22 in pilots:
        folder=seed/f'axis{family}.22'
        for idx in pilots[22][0]:
            shallow[idx]=len(read(receipt(folder,idx))['hits'])
    return Adaptive(ids,order,base,covered,feedback,family,symmetry,shallow)
