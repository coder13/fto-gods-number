"""Count trace-normal paths after sound full-site five-turn substitutions."""
import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import identity, moves, step


def automaton(patterns):
    nxt=[{}];fail=[0];bad=[False]
    for word in patterns:
        q=0
        for m in word:
            if m not in nxt[q]:
                nxt[q][m]=len(nxt);nxt.append({});fail.append(0);bad.append(False)
            q=nxt[q][m]
        bad[q]=True
    queue=deque()
    for m in range(16):
        if m in nxt[0]:queue.append(nxt[0][m])
        else:nxt[0][m]=0
    while queue:
        q=queue.popleft()
        bad[q]|=bad[fail[q]]
        for m in range(16):
            if m in nxt[q]:
                v=nxt[q][m];fail[v]=nxt[fail[q]][m];queue.append(v)
            else:nxt[q][m]=nxt[fail[q]][m]
    return nxt,bad


def counts(patterns,depth):
    nxt,bad=automaton(patterns);cur={0:1};out=[1]
    for _ in range(depth):
        fresh=Counter()
        for q,n in cur.items():
            for m in range(16):
                v=nxt[q][m]
                if not bad[v]:fresh[v]+=n
        cur=fresh;out.append(sum(cur.values()))
    return out,len(nxt)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists() or a.output.with_suffix('.tsv').exists():p.error('fresh output required')
    t=time.perf_counter()
    comm=[[step(moves[i],moves[j])==step(moves[j],moves[i])
           for j in range(8)] for i in range(8)]
    # The face commutation graph is a matching for this puzzle.
    if any(sum(comm[i][j] for j in range(8) if i!=j)!=1 for i in range(8)):
        raise ValueError('commutation graph')
    base=[]
    for x in range(16):
        for y in range(16):
            f,g=x%8,y%8
            if f==g or (comm[f][g] and f>g):base.append((x,y))
            if f==g:continue
            for z in range(16):
                if z%8==f and comm[f][g]:base.append((x,y,z))
    order=sorted(range(16),key=lambda m:(m%8,m//8))
    def allowed(w,m):
        f=m%8
        for x in reversed(w):
            g=x%8
            if g==f:return False
            if not comm[f][g]:break
            if g>f:return False
        return True
    seen={identity:()};layer=[((),identity)];rules=[];levels=[]
    for d in range(1,6):
        fresh=[];duplicates=0
        for w,s in layer:
            for m in order:
                if not allowed(w,m):continue
                v=w+(m,);z=step(s,moves[m])
                old=seen.get(z)
                if old is None:seen[z]=v
                else:
                    duplicates+=1
                    if d<5:raise ValueError('unexpected shorter relation')
                    rules.append((v,old))
                fresh.append((v,z))
        levels.append(dict(depth=d,words=len(fresh),duplicates=duplicates));layer=fresh
    def act(w):
        s=identity
        for m in w:s=step(s,moves[m])
        return s
    if any(act(x)!=act(y) or len(y)>len(x) for x,y in rules):
        raise ValueError('unsound rule')
    plain,n0=counts(base,23)
    pruned,n1=counts(base+[w for w,_ in rules],23)
    if plain[:6]!=[1]+[x['words'] for x in levels]:raise ValueError('base DFA')
    raw=''.join(''.join(format(m,'x') for m in x)+'\t'+
                ''.join(format(m,'x') for m in y)+'\n' for x,y in rules).encode()
    a.output.with_suffix('.tsv').write_bytes(raw)
    result=dict(scope='Full 60-site action equality for each local substitution. '
                      'Counts bound canonical candidate spellings, not distinct puzzle states.',
                levels=levels,rules=len(rules),rules_sha256=hashlib.sha256(raw).hexdigest(),
                baseline_automaton=n0,pruned_automaton=n1,
                trace_counts=plain,filtered_counts=pruned,seconds=time.perf_counter()-t)
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('rules','levels','seconds')},indent=2))
    for d in (8,14,23):print(d,plain[d],pruned[d],pruned[d]/plain[d])
if __name__=='__main__':main()
