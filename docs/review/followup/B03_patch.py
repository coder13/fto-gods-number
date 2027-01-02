"""Check all sources losing all fixed-side entrances if the B03 orbit is removed."""
from pathlib import Path
import sys,json,os
from collections import Counter
here=Path(__file__).resolve().parent
H=Path(os.getenv('FTO_H200',str(Path(__file__).resolve().parents[3]/'lower/h200')))
sys.path[:0]=[str(here.parent/'portfolio'),str(H)]
from pairs import G,act,moves,chosen,sites,goals
from extend23 import check,rename
from single_target import check_solution
def decode(w):return [int(i,16) for i in w]
def encode(w):return ''.join(format(i,'x') for i in w)
def transform(x,p,c):return act(c,act(x,p))
def inv(p):return bytes(p.index(i) for i in range(60))
r,=json.loads((here/'B03-forced.json').read_text())
bypasses=json.loads((here/'B03-six.json').read_text())
bypasses+=json.loads((here/'B03-extra.json').read_text())
Y=bytes.fromhex(r['destination'])
T=bytes.fromhex((here/'B03.tsv').read_text().split()[1])
assert Y==transform(T,bytes.fromhex(r['site']),bytes.fromhex(r['color']))
assert act(Y,sites[0])==chosen[r['slice']]
w04,=[w for name,prefix,x,w in (s.split() for s in (here/'B-selected-positive.tsv').read_text().splitlines()) if prefix=='04']
w03='b4'+w04
print('B03 upper witness',w03,check_solution(here/'B03.tsv',decode(w03),23)['frame'])
bad={transform(T,p,c) for p,c in G}
assert len(bad)==len(G)
pal=[set(),set()]
for p,c in G:
    s=int(p[sites[1][0]] in sites[0])
    for z in chosen:pal[s].add(bytes(c[z[sites[0].index(p[j])]] for j in sites[s]))
assert [len(x) for x in pal]==[6912,6912]
def inside(x,s):return act(x,sites[s]) in pal[s]
assert all(inside(y,0)+inside(y,1)==1 for y in bad)
actions={bytes(range(60)),*moves,*(act(a,b) for a in moves for b in moves)}
assert len(actions)==225
sources=[act(Y,inv(a)) for a in actions]
assert len(set(sources))==225
lost=[]; other=[]; stats=Counter(); survivors=[]
for x in sources:
    ends=[act(x,a) for a in actions]
    fixed={z for z in ends if inside(z,0)}
    assert Y in fixed
    if not fixed-bad:
        lost.append(x)
        alt={z for z in ends if inside(z,1)}-bad
        other.append(len(alt));assert alt
    else:survivors.append(min(fixed-bad))
    stats[len(fixed & bad),bool(fixed-bad)]+=1
print('original arrivals by (# in B03 orbit, alternative exists)',stats)
assert {x for x in lost if any(act(x,a)==Y for a in moves)}=={act(Y,moves[14])}
assert set(lost)=={bytes.fromhex(row['start']) for row in bypasses} and len(lost)==6
print('losses per Y',len(lost),'other-side alternatives outside orbit',sorted(other))
# Every lost entrance reaches a Y-image. Transport its start back to this representative.
# Conversely transport every certified exception out and replay the direct words.
direct=[{},{}]
for p,c in G:
    y=transform(Y,p,c)
    s=int(inside(y,1))
    assert set(p[i] for i in sites[s])==set(sites[0])
    back=inv(p)
    assert {act(back,act(m,p)) for m in moves}==set(moves)
    assert {transform(f,p,c) for f in goals}==set(goals)
    assert all(inside(u,s) and u not in bad for u in (transform(z,p,c) for z in survivors))
    for row in bypasses:
        x=transform(bytes.fromhex(row['start']),p,c)
        arrivals=[act(x,a) for a in actions]
        assert {z for z in arrivals if inside(z,s)}=={y}
        assert any(inside(z,1-s) and z not in bad for z in arrivals)
        w=rename(p,decode(row['word']))
        check(x,w,23)
        assert x not in direct[s]
        direct[s][x]=encode(w)
assert set(direct[0]).isdisjoint(direct[1])
for i,d in enumerate(direct):
    print('fixed side',i,'dual-replayed starts',len(d),'lengths',Counter(map(len,d.values())))
    assert len(d)==1728
    (here/f'B03-bypass-side{i}.tsv').write_text(''.join(f'{x.hex()}\t{w}\n' for x,w in sorted(d.items())))
print('both sides union',len(set(direct[0])|set(direct[1])))
