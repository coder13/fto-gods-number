"""Explore safe word pruning from exact permutations of short move words.

A discarded word has the same full site permutation as a shorter word or
a lexicographically earlier word of equal length. Replacing it inside
any word preserves its action on every state and decreases shortlex.
The resulting irreducible language therefore retains a shortest solution.
This is an offline experiment, independent of the production search.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from time import monotonic

from model import allow, identity, moves


def discover(depth):
    order=sorted(range(16),key=lambda m:(m%8,m//8))
    seen={identity: b''}
    frontier=[(b'',identity)]
    forbidden=defaultdict(set)
    rules=[]
    for d in range(1,depth+1):
        nxt=[]
        for w,perm in frontier:
            for m in order:
                if w and not allow[w[-1]*16+m]:
                    continue
                word=w+bytes([m])
                if any(word[-k:] in forbidden[k] for k in range(3,d)):
                    continue
                q=bytes(perm[j] for j in moves[m])
                old=seen.get(q)
                if old is not None:
                    if d>=3:
                        forbidden[d].add(word)
                        rules.append((word,old))
                    continue
                seen[q]=word
                nxt.append((word,q))
        frontier=nxt
        print('depth',d,'canonical',len(nxt),'new rules',len(forbidden[d]),flush=True)
    return rules


def counts(rules,depth):
    bad={w for w,_ in rules}
    keep=max([2]+[len(w) for w in bad])-1
    order=range(16)
    plain={b'':1}
    reduced={b'':1}
    result=[]
    for d in range(1,depth+1):
        def advance(states,prune):
            out=defaultdict(int)
            for suffix,n in states.items():
                for m in order:
                    if suffix and not allow[suffix[-1]*16+m]:
                        continue
                    w=suffix+bytes([m])
                    if prune and any(w[-k:] in lengths[k] for k in range(3,min(len(w),keep+1)+1)):
                        continue
                    out[w[-keep:]]+=n
            return out
        lengths=defaultdict(set)
        for w in bad: lengths[len(w)].add(w)
        plain=advance(plain,False)
        reduced=advance(reduced,True)
        result.append((d,sum(plain.values()),sum(reduced.values())))
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--relations',type=int,default=4,choices=(3,4,5))
    p.add_argument('--count-depth',type=int,default=23)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    start=monotonic()
    rules=discover(a.relations)
    result={'relations_through':a.relations,
            'rules_by_length':dict(sorted(Counter(len(w) for w,_ in rules).items())),
            'counts':[{'depth':d,'normal':n,'reduced':r} for d,n,r in counts(rules,a.count_depth)]}
    if a.output:
        with a.output.open('x') as f:
            json.dump(result,f,indent=2); f.write('\n')
    print('rules',result['rules_by_length'],'last counts',result['counts'][-1],
          'seconds',round(monotonic()-start,2),flush=True)


if __name__=='__main__':
    main()
