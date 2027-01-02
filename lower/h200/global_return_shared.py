"""Group the fifth-layer checks by an earlier corner assignment, without claiming hits."""
from collections import Counter, defaultdict
import json
from global_gaps import ROOT as R, answers, selected
from model import group_actions, moves, require, solved, step
from neighbor_seeds import canonical


def group():
    bank = answers([R/'global-return-pilot.tsv'])
    targets = {x for xs in selected(R/'global-return-next.tsv',200).values() for x in xs}
    require(bank.keys()==targets and len(targets)==815,'pilot ledger')
    extra = answers([R/'global-return-extra.tsv'])
    require(len(extra)==1 and all(x in bank and len(w)<=20<len(bank[x]) for x,w in extra.items()),
            'bad recycled solution')
    bank.update(extra)
    missing = sorted(x for x in targets if len(bank[x])>20)
    require(len(missing)==212,'residual')
    # Full-state canonicalization with the body ordered first.
    actions = group_actions()
    neighbor, = {canonical(step(solved,m)[24:])[0] for m in moves}
    cache = {}
    def key(x):
        b = x[24:]
        if b not in cache:
            k = canonical(b)[0]
            cache[b] = [g for g,(p,c) in enumerate(actions) if step(c,step(x,p))[24:]==k]
        return min(step(c,step(x,p)) for g in cache[b] for p,c in [actions[g]])
    options = [defaultdict(list),defaultdict(list)]
    for i,x in enumerate(missing):
        for m,t in enumerate(moves):
            y = step(x,t)
            a = key(y)
            if a[24:]!=neighbor:
                continue
            options[0][a].append((i,[m]))
            for n,v in enumerate(moves):
                z = step(y,v)
                if canonical(z[24:])[0]==solved[24:]:
                    options[1][key(z)].append((i,[m,n]))
    for d,table in enumerate(options,1):
        # These are alternative sufficient hypotheses. A shorter solution
        # on a shared parent could replace several checks at once.
        coverage = {s:{i for i,p in pairs} for s,pairs in table.items()}
        todo = set(range(len(missing)))
        chosen = []
        while todo:
            x = min(coverage,key=lambda k:(-len(todo&coverage[k]),k))
            fresh = todo&coverage[x]
            require(fresh,'unreachable parent')
            chosen.append((x,sorted(fresh)))
            todo -= fresh
        yield dict(limit=20-d,distinct=len(table),greedy=len(chosen),
                   multiplicity=dict(sorted(Counter(map(len,coverage.values())).items())),
                   counts_by_known_solution=dict(sorted(Counter(
                       len(bank[missing[i]]) for _,indices in chosen for i in indices).items())),
                   groups=[dict(parent=x.hex(),requests=[missing[i].hex() for i in indices])
                           for x,indices in chosen])


if __name__=='__main__':
    print(json.dumps(list(group()),indent=2))
