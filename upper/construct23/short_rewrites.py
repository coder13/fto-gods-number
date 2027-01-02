"""Discover 6-to-5 or shorter labelled-site word substitutions.

Rules are sound by exact permutation equality. Applying a rule to any
full state preserves its action. This is a positive-only word shortener.
"""
import argparse
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import sys,time
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'lower/h200')]
from model import identity,moves,step,play,allow

def fmt(w): return ''.join(format(m,'x') for m in w)
def parse(w): return tuple(int(c,16) for c in w)

def normalize(w):
    w=list(w); i=0
    while i+1<len(w):
        a,b=w[i:i+2]
        if a%8==b%8:
            w[i:i+2]=[] if a!=b else [a^8]
            i=max(0,i-1)
        elif not allow[16*a+b]:
            w[i],w[i+1]=b,a
            i=max(0,i-1)
        else: i+=1
    return tuple(w)

def build():
    short={}; rules={}
    def visit(p,w):
        if len(w)<=5:
            old=short.get(p)
            if old is None or len(w)<len(old):short[p]=w
        elif p in short:
            v=short[p]
            if len(v)<len(w):rules[w]=v
        if len(w)<6:
            for m in range(16):
                if not w or allow[16*w[-1]+m]:
                    visit(step(p,moves[m]),w+(m,))
    # Separate passes ensure every shorter endpoint is indexed first.
    def index(p,w):
        old=short.get(p)
        if old is None or len(w)<len(old):short[p]=w
        if len(w)<5:
            for m in range(16):
                if not w or allow[16*w[-1]+m]:index(step(p,moves[m]),w+(m,))
    index(identity,())
    visit(identity,())
    assert all(play(identity,w)==play(identity,v) for w,v in rules.items())
    return rules,len(short)

def reducer(rules, long_rules=None):
    long_rules = long_rules or {}
    @lru_cache(maxsize=100000)
    def shorten(w):
        w=normalize(w)
        while True:
            changed=False
            for n,table in ((6,rules),(7,long_rules)):
                for i in range(len(w)-n+1):
                    v=table.get(w[i:i+n])
                    if v is not None:
                        w=normalize(w[:i]+v+w[i+n:])
                        changed=True
                        break
                if changed: break
            if not changed:return w
    return shorten

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    t=time.monotonic();rules,n=build()
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'rules.tsv').write_text(''.join(f'{fmt(w)}\t{fmt(v)}\n' for w,v in sorted(rules.items())))
    r=dict(short_endpoints=n,rules=len(rules),costs=dict(Counter(len(w)-len(v) for w,v in rules.items())),
           seconds=round(time.monotonic()-t,3),scope='Normalized six-turn words with an equal labelled-site permutation at ≤5 turns.')
    (a.output/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r))
if __name__=='__main__':main()
