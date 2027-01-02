"""Measure marginal shortlex pruning against the project's normal grammar."""
import argparse
import json
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from model import identity, moves, allow, play, require

HERE=Path(__file__).resolve().parent
RULES=HERE/'results/global-checker-shortlex-rules.json'
ALPHABET='0123456789abcdef'


def rank(w):
    return len(w),tuple((int(c,16)%8,int(c,16)//8) for c in w)


def normal(w):
    return all(allow[16*int(a,16)+int(b,16)] for a,b in zip(w,w[1:]))


def verify(rules):
    for a,b in rules.items():
        require(a and all(c in ALPHABET for c in a+b), 'alphabet')
        require(normal(a) and rank(b)<rank(a), 'nondecreasing rule')
        require(play(identity,[int(c,16) for c in a]) ==
                play(identity,[int(c,16) for c in b]), 'site identity')


def counts(patterns, depth=23):
    # All singletons retain the previous move for the normal grammar.
    prefixes={''}|set(ALPHABET)
    for w in patterns:
        prefixes.update(w[:i] for i in range(1,len(w)))
    transitions={}
    for p in prefixes:
        row=[]
        for c in ALPHABET:
            if p and not normal(p[-1]+c):
                row.append(None)
                continue
            q=p+c
            if any(q[-i:] in patterns for i in range(2,min(len(q),5)+1)):
                row.append(None)
                continue
            while q not in prefixes:
                q=q[1:]
            row.append(q)
        transitions[p]=row
    mass={'':1}
    out=[1]
    for _ in range(depth):
        nxt=Counter()
        for p,n in mass.items():
            for q in transitions[p]:
                if q is not None:
                    nxt[q]+=n
        mass=nxt
        out.append(sum(mass.values()))
    return out,len(prefixes)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--bench',action='store_true')
    args=parser.parse_args()
    r=json.loads(RULES.read_text())
    verify(r)
    a,_=counts(set())
    b,n=counts(set(r))
    require(a[5]==449280, 'normal count control')
    result=dict(rules=len(r),automaton_prefixes=n,normal=a,filtered=b,
                removed_fraction={str(d):(a[d]-b[d])/a[d] for d in (18,23)})
    if args.bench:
        with tempfile.TemporaryDirectory() as td:
            d=Path(td)
            (d/'moves').write_bytes(b''.join(moves)+allow)
            (d/'patterns').write_text('\n'.join(sorted(r))+'\n')
            subprocess.run(['c++','-O3','-std=c++17',str(HERE/'global_checker_move_pruning.cpp'),
                            '-o',str(d/'bench')],check=True)
            result['benchmark']=json.loads(subprocess.check_output(
                [str(d/'bench'),str(d/'moves'),str(d/'patterns'),'7'],text=True))
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__':
    main()
