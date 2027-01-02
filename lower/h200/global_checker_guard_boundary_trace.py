"""Bounded positive rewrite search for the two selected-slice controls.

Searches the trace and equal-length identity neighbourhood of the known
23-turn scramble. No hit is an exclusion.
"""
from collections import deque
from hashlib import sha256
from pathlib import Path
import gzip,json
from global_checker_guard_slice_seeds import ROOT,inv,transform
from model import moves,group_actions,play,solved,identity,step,undo
from family_wave_dual import check

RULE_SHA='79ed581a69e68abc3595b6cde9502b5affc3dbf7841a4d0723868c2fefbf7899'
def main(cap=5000):
    rows=json.loads((ROOT/'results/global-checker-guard-boundary.json').read_text())['rows']
    group=group_actions();wanted={}
    for i,r in enumerate(rows):
        p,c=group[r['control_transport']]
        wanted[transform(bytes.fromhex(r['state']),p,c)]=i
    initial=tuple(int(c,16) for c in json.loads(
        (ROOT/'results/single-target/A23.json').read_text())['result']['scramble'])
    a=play(solved,initial)
    suffixes={(m,n) for m in range(16) for n in range(16)
              if play(a,undo([m,n])) in wanted}
    raw=gzip.decompress((ROOT/'results/family-wave/shortlex-rules-depth6.txt.gz').read_bytes())
    assert sha256(raw).hexdigest()==RULE_SHA
    rules={}
    for line in raw.decode().splitlines():
        a1,b1=line.split()
        u=tuple(int(c,16) for c in a1);v=tuple(int(c,16) for c in b1)
        if len(u)!=len(v):continue
        rules.setdefault(u,set()).add(v);rules.setdefault(v,set()).add(u)
    commute=[[step(x,y)==step(y,x) for y in moves] for x in moves]
    q=deque([initial]);seen={initial};found={};processed=0
    while q and processed<cap and len(found)<len(rows):
        v=q.popleft();processed+=1
        for i in range(23):
            for j in range(i+1,23):
                if (v[i],v[j]) not in suffixes:continue
                if not all(commute[v[i]][v[k]] for k in range(i+1,23) if k!=j):continue
                if not all(commute[v[j]][v[k]] for k in range(j+1,23)):continue
                prefix=tuple(v[k] for k in range(23) if k not in (i,j))
                rawstate=play(solved,prefix)
                if rawstate not in wanted:continue
                ri=wanted[rawstate]
                if ri in found:continue
                r=rows[ri];p,c=group[r['control_transport']];pi=inv(p)
                cm=[moves.index(step(inv(pi),step(m,pi))) for m in moves]
                solution=[cm[m] for m in undo(prefix)]
                check(bytes.fromhex(r['state']),solution,21)
                found[ri]=dict(solution=''.join(format(m,'x') for m in solution))
        if len(found)==len(rows):break
        for i in range(22):
            if commute[v[i]][v[i+1]]:
                t=v[:i]+(v[i+1],v[i])+v[i+2:]
                if t not in seen and len(seen)<cap:
                    seen.add(t);q.append(t)
        for n in (5,6):
            for i in range(24-n):
                for z in sorted(rules.get(v[i:i+n],())):
                    assert play(identity,v[i:i+n])==play(identity,z)
                    t=v[:i]+z+v[i+n:]
                    if t not in seen and len(seen)<cap:
                        seen.add(t);q.append(t)
    return dict(scope='Capped positive-only search in the known control scramble trace. '
                'No hit does not exclude a solution.',
                cap=cap,processed=processed,discovered=len(seen),
                queue_remaining=len(q),suffix_pairs=len(suffixes),
                targets=len(rows),solutions=found)
if __name__=='__main__':print(json.dumps(main(),indent=2))
