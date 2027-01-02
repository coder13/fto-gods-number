"""Independent high-order census by generating the actual fixed bodies.

No edge census, subgroup inversion, or body-counting recurrence. Project a
body stabilizer to its site permutations. The kernel fixes all twelve
edge labels, hence is trivial (checked below). Enumerate the subgroups of
the 48-site-action group up to conjugacy. For each, try every lift of
its generators compatible with the cycle structure of the edges. Generate
all legal fixed rows by constraint propagation, then take full body
orbits. A conjugate site subgroup suffices because the conjugator lifts.
"""
import gzip
import json
from collections import Counter
from pathlib import Path
from model import moves, require, solved, step
from symmetry_crosscheck_small import direct, finish, orbit, state_classes

ROOT=Path(__file__).resolve().parent/'results'


def covered():
    # Read actual completed IDs, not the proposed queue. For the original
    # 31 families use local ledger headers, for others replay the catalogue.
    pilot=(ROOT/'pilot24/index-at-handoff.tsv').read_text().splitlines()[1:]
    completed=(ROOT/'runpod-a40/completed.tsv').read_text().splitlines()[1:]
    ids=[int(row.split()[0]) for row in pilot+completed]
    require(sorted(ids)==list(range(1438)),'completed ID partition')
    with gzip.open(ROOT/'pilot24/catalogue.gz','rt') as f:
        bases=[line.split()[2] for line in f]
    require(len(bases)==1407,'catalogue length')
    for i in ids:
        if i<31:
            with gzip.open(ROOT/f'ledger/{i}.txt.gz','rt') as f:
                yield bytes.fromhex(next(f).split()[1])
        else:
            x=solved
            for m in bases[i-31]:
                x=step(x,moves[int(m,16)])
            yield x[24:]
    for path in sorted((ROOT/'neighbors-20261231').glob('*.txt.gz')):
        with gzip.open(path,'rt') as f:
            yield bytes.fromhex(next(f).split()[1])


def main():
    edge_stabs=Counter()
    high=direct(edge_stabs)
    done={}
    for b in covered():
        images=orbit(b)
        key=min(images)
        require(key not in done,'duplicate selected orbit')
        done[key]=576//len(images)
    require(len(done)==1446,'completed class count')
    solved_key=min(orbit(solved[24:]))
    require(solved_key not in done and high.get(solved_key)==48,'solved orbit')
    ledger=ROOT/'solved-body.txt.gz'
    if ledger.exists():
        with gzip.open(ledger,'rt') as f:
            require(next(f).split()==['FTO1',solved[24:].hex()],'solved body header')
            require(sum(1 for _ in f)==11520,'solved body rows')
        done[solved_key]=48
    high_done={b:h for b,h in done.items() if h>=8}
    require({b:h for b,h in high.items() if h>=8}=={**high_done,solved_key:48},
            'high-order set difference')
    require(not any(h==6 for h in done.values()),'unexpected order-six coverage')
    print('covered high-order bodies',len(high_done),'missing',[] if solved_key in done else [solved_key.hex()],flush=True)
    all_high=Counter()
    known=Counter()
    high_stabs=Counter()
    for b,h in (high|done).items():
        counts,stab=state_classes(b,h)
        if h>=6:
            all_high.update(counts)
            high_stabs[stab]+=1
        if b in done: known.update(counts)
        if b==solved_key: print('solved-body corner orbits',sorted(counts.items()))
    data=json.loads((ROOT/'symmetry-census.json').read_text())
    def check(name,counts,threshold):
        expected={int(k):v for k,v in data[name].items() if int(k)>=threshold and v}
        actual={k:v for k,v in counts.items() if k>=threshold and v}
        require(actual==expected,(name,actual,expected))
        print(name,'order >=',threshold,sorted(actual.items()))
    edges,bodies,states=finish(high_stabs,Counter(high.values()),all_high,edge_stabs)
    check('edge_classes_by_stabilizer',edges,1)
    check('body_classes_by_stabilizer',bodies,1)
    check('full_state_classes_by_stabilizer',states,1)
    check('covered_body_classes_by_stabilizer',Counter(done.values()),1)
    check('covered_full_state_classes_by_stabilizer',known,1)
    check('remaining_body_classes_by_stabilizer',bodies-Counter(done.values()),1)
    check('remaining_full_state_classes_by_stabilizer',states-known,1)


if __name__=='__main__':
    main()
