"""Tighten the one-interruption capacity by stripping removable setup tails.

A setup is followed by H* A? H*. Choose a shortest setup among
representations within the total budget. No nonempty terminal setup
segment can have an H representation of length at most its own length:
it could be moved to the beginning of the suffix. The finite test below
recognizes such segments up to a configurable length.
"""
import argparse
from collections import Counter, deque
from hashlib import sha256
import gzip
import json
from pathlib import Path

from global_checker_route import A,B
from model import allow, identity, moves, require

PAD=bytes(196)
TOTAL=31408133379194880000000


def mul(p,q):
    return q.translate(p+PAD)


def forbidden(side,depth):
    """Normal terminal segments movable into H without increasing cost."""
    gens=[m for f in side for m in (f,f+8)]
    hdist={identity:0};front=[identity]
    for d in range(1,depth+1):
        nxt=[]
        for p in front:
            for m in gens:
                q=mul(p,moves[m])
                if q not in hdist: hdist[q]=d;nxt.append(q)
        front=nxt
    patterns={(m,) for m in gens}
    def visit(word,p):
        if word and word[-1]%8 not in side and hdist.get(p,depth+1)<=len(word):
            # Only the shortest forbidden suffixes are needed.
            if not any(word[i:] in patterns for i in range(1,len(word))):
                patterns.add(word)
        if len(word)==depth:return
        for m in range(16):
            if not word or allow[16*word[-1]+m]:
                visit(word+(m,),mul(p,moves[m]))
    visit((),identity)
    return patterns,len(hdist)


def prefix_counts(patterns,limit,avoid=()):
    # Aho-Corasick with the last move included for local normality.
    children=[{}];fail=[0];terminal=[False];blocked=[False]
    avoid=set(avoid)
    for word in sorted(set(patterns)|avoid):
        s=0
        for m in word:
            if m not in children[s]:
                children[s][m]=len(children)
                children.append({});fail.append(0);terminal.append(False);blocked.append(False)
            s=children[s][m]
        if word in patterns: terminal[s]=True
        if word in avoid: blocked[s]=True
    q=deque(children[0].values())
    while q:
        s=q.popleft()
        terminal[s] |= terminal[fail[s]]
        blocked[s] |= blocked[fail[s]]
        for m,t in children[s].items():
            f=fail[s]
            while f and m not in children[f]: f=fail[f]
            fail[t]=children[f].get(m,0)
            q.append(t)
    trans=[]
    for s in range(len(children)):
        row=[]
        for m in range(16):
            f=s
            while f and m not in children[f]:f=fail[f]
            row.append(children[f].get(m,0))
        trans.append(row)
    # Do not reject earlier matches. Only a suffix at the end of a
    # candidate setup is removable.
    mass={(0,-1):1};counts=[1]
    for _ in range(limit):
        nxt=Counter()
        for (s,last),n in mass.items():
            for m,t in enumerate(trans[s]):
                if not blocked[t] and (last<0 or allow[16*last+m]):nxt[t,m]+=n
        mass=nxt
        counts.append(sum(n for (s,_),n in mass.items() if not terminal[s]))
    return counts,len(children)


def run(depth,source):
    from global_checker_shortlex import verify
    cert=Path(__file__).parent/'results/family-wave/shortlex-rules-depth6.txt.gz'
    with gzip.open(cert,'rb') as f: raw=f.read()
    expected=json.loads((cert.parent/'shortlex-depth6.json').read_text())['verified_rules_sha256']
    require(sha256(raw).hexdigest()==expected,'shortlex certificate digest')
    rules=dict(line.split() for line in raw.decode().splitlines())
    require(len(rules)==len(raw.splitlines()),'duplicate rule')
    verify(rules)
    avoid={tuple(int(c,16) for c in w) for w in rules}
    require(1<=depth<=6,'bounded pattern depth')
    caps=list(map(int,json.loads(source.read_text())['suffix_caps']))
    require(len(caps)>=24 and all(a<=b for a,b in zip(caps,caps[1:])),
            'suffix capacities')
    rows=[]
    for side in (A,B):
        pats,h=forbidden(side,depth)
        counts,states=prefix_counts(pats,12,avoid)
        rows.append(dict(side=list(side),patterns=len(pats),subgroup_ball=h,
                         automaton_states=states,eligible_prefixes=counts,
                         upper=sum(counts[d]*caps[23-d] for d in range(13))))
    upper=sum(r['upper'] for r in rows)
    return dict(pattern_depth=depth,verified_shortlex_rules=len(avoid),rows=rows,upper=upper,population=TOTAL,
                fraction=upper/TOTAL,
                scope='Upper bound for <=12 setup then H* opposite? H*, total <=23. '
                      'Assumes supplied suffix caps. No unrestricted distance claim.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--depth',type=int,default=5)
    p.add_argument('--caps',type=Path,default=Path(__file__).parent/
                   'results/family-wave/checker-interrupt-capacity-v9/bounds.json')
    a=p.parse_args()
    print(json.dumps(run(a.depth,a.caps),indent=2))
