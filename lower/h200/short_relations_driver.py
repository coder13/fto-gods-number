"""Discover and independently verify short permutation rewrites, then count words.

This is a planning experiment. It does not change the production worker.
"""
import argparse
from collections import Counter, deque
import json
from pathlib import Path
import subprocess
import tempfile

from model import allow, identity, moves, play

HERE=Path(__file__).resolve().parent
DIGITS='0123456789abcdef'


def decode(s):
    return bytes() if s=='-' else bytes(DIGITS.index(c) for c in s)


def shortlex(w):
    return len(w),tuple((m%8)*2+m//8 for m in w)


def discover(depth):
    if depth not in (3,4,5,6):
        raise ValueError('depth must be 3..6')
    with tempfile.TemporaryDirectory() as tmp:
        binary=Path(tmp)/'discover'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'short_relations.cpp'),
                        '-o',str(binary)],check=True)
        data='\n'.join([str(depth),*(' '.join(map(str,m)) for m in moves),
                        ' '.join(map(str,allow))])+'\n'
        run=subprocess.run([binary],input=data,text=True,capture_output=True,check=True)
    rules=[]
    for line in run.stdout.splitlines():
        a,b=map(decode,line.split())
        if not shortlex(b)<shortlex(a) or play(identity,a)!=play(identity,b):
            raise ValueError('invalid permutation rewrite')
        rules.append((a,b))
    if len({a for a,_ in rules})!=len(rules):
        raise ValueError('duplicate rule')
    return rules


def word_counts(rules,depth):
    # Aho-Corasick automaton for forbidden substrings, including the
    # existing adjacent-face restrictions.
    bad=[bytes((a,b)) for a in range(16) for b in range(16)
         if not allow[a*16+b]]+[a for a,_ in rules]
    child=[{}]
    reject=[False]
    for w in bad:
        q=0
        for m in w:
            if m not in child[q]:
                child[q][m]=len(child)
                child.append({})
                reject.append(False)
            q=child[q][m]
        reject[q]=True
    fail=[0]*len(child)
    trans=[[0]*16 for _ in child]
    todo=deque()
    for m,q in child[0].items():
        trans[0][m]=q
        todo.append(q)
    while todo:
        q=todo.popleft()
        reject[q] |= reject[fail[q]]
        for m in range(16):
            t=child[q].get(m)
            if t is None:
                trans[q][m]=trans[fail[q]][m]
            else:
                trans[q][m]=t
                fail[t]=trans[fail[q]][m]
                todo.append(t)
    counts={0:1}
    result=[]
    for d in range(1,depth+1):
        nxt=Counter()
        for q,n in counts.items():
            for t in trans[q]:
                if not reject[t]:
                    nxt[t]+=n
        counts=nxt
        result.append(sum(counts.values()))
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--relations',type=int,default=6)
    p.add_argument('--count-depth',type=int,default=23)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    if not 1<=a.count_depth<=30: p.error('count depth must be 1..30')
    rules=discover(a.relations)
    normal=word_counts([],a.count_depth)
    reduced=word_counts(rules,a.count_depth)
    result={'relations_through':a.relations,
            'rules_by_length':dict(sorted(Counter(len(w) for w,_ in rules).items())),
            'counts':[dict(depth=i,normal=n,reduced=r)
                      for i,(n,r) in enumerate(zip(normal,reduced),1)]}
    if a.output:
        with a.output.open('x') as f:
            json.dump(result,f,indent=2); f.write('\n')
    print('rules',result['rules_by_length'],'last',result['counts'][-1])


if __name__=='__main__':
    main()
