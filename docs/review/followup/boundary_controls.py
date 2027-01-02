"""Replay every selected two-turn neighbor of A and find the analogous B controls."""
import os,sys,json,gzip
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
home=Path(__file__).resolve().parents[3]
H=Path(os.getenv('FTO_H200',str(home/'lower/h200')))
R=Path(os.getenv('FTO_23',str(home/'data/FTO-23')))
sys.path[:0]=[str(here.parent/'portfolio'),str(H),str(R)]
from check import Astate,act,moves,goals,G,which,select,pairs
from extend23 import check
cwd=Path.cwd()
os.chdir(R)
import model23 as rec
os.chdir(cwd)
assert moves==rec.M and set(goals)==set(rec.F)
def enc(w):return ''.join(format(i,'x') for i in w)
def dec(w):return [int(i,16) for i in w]
def image(x,g):return act(g[1],act(x,g[0]))
def word(w,g):
    p=g[0];inv=bytes(p.index(i) for i in range(60))
    return [moves.index(act(inv,act(moves[i],p))) for i in w]
def enters(x):return bool(set(which(x))&set(select))
def targets(x):
    assert not any(enters(y) for y in [x]+[act(x,p) for p in moves])
    t={act(x,p):list(w) for p,w in pairs.items() if enters(act(x,p))}
    assert len(t)==96
    return t
rows=[]
for l in (R/'four.tsv').read_text().splitlines():
    k,_,w=l.split('\t');x=bytes.fromhex(k)+rec.B
    rows.append((x,rec.parse(w)))
A0=rows[1][0];assert sum(image(A0,g)==Astate for g in G)==48
A=targets(Astate)
stab=[g for g in G if image(Astate,g)==Astate]
b=H/'center-fibers-audit/boundary1'
new=json.loads((b/'decision.json').read_text())['result']
bank={}
for pref,s in [('09','da7d06b7c1651031b950a'),('03',new['solution'])]:
    x=rec.mul(Astate,dec(pref)); assert x in A
    if pref=='03':assert x.hex()==new['target']
    for g in stab:
        y=image(x,g);w=word(dec(s),g)
        assert len(w)==21 and y not in bank
        check(y,w,21);check(Astate,A[y]+w,23);bank[y]=(pref,enc(w))
assert set(bank)==set(A)
(here/'A-selected-96.tsv').write_text(''.join(f'{enc(A[y])}\t{y.hex()}\t{bank[y][1]}\n' for y in sorted(A,key=A.get)))
print('A',len(A),'distinct 21-turn witnesses and',len(A),'full paths dual-replayed from A')
B=rows[0][0]
assert sum(image(B,g)==B for g in G)==16
assert {image(x,g) for x,w in rows if x!=A0 for g in G}=={image(B,g) for g in G}
t=targets(B)
def canon(y):return min(image(y,g) for g in G)
groups={};raw={}
for y,path in sorted(t.items(),key=lambda v:v[1]):
    k=canon(y)
    groups.setdefault(k,[]).append(y)
    for g in G:raw[image(y,g)]=k
assert not set(groups)&{canon(y) for y in A}
print('B',len(t),'distinct two-move endpoints. Full orbit sizes within this set',list(map(len,groups.values())))
# Distinguish exact state matches from any same-orbit witness.
found=Counter()
for x,w in rows:
    v=rec.mul(x,w[:2])
    if v in raw:found[raw[v]]+=1
print('B matches from release word prefixes',sum(found.values()))
for fn in [b/'subsequence-witnesses.tsv.gz',b/'subsequence-extended-witnesses.tsv.gz',H/'results/global-checker-guard-slice-witnesses.tsv.gz']:
    if not fn.exists():continue
    hits=0
    for line in gzip.open(fn,'rt'):
        r,x,w=line.split()
        if bytes.fromhex(x) in raw:
            assert len(w)<=21;found[raw[bytes.fromhex(x)]]+=1;hits+=1
    print(fn.name,hits)
out=[]
for k,ys in groups.items():
    y=ys[0];pref=t[y]
    scramble=rec.undo(rows[0][1])+pref
    assert any(rec.mul(start,scramble)==y for start in rec.F)
    out.append(dict(prefix=enc(pref),target=y.hex(),orbit_in_set=len(ys),supplied_hits=found[k],from_B=B.hex(),start_frame=next(i for i,g in enumerate(rec.F) if rec.mul(g,scramble)==y),scramble=enc(scramble)))
print('B representative prefixes',[(r['prefix'],r['supplied_hits']) for r in out])
(here/'B-selected-controls.json').write_text(json.dumps(out,indent=2)+'\n')
# Map each B orbit to an A target having the same 36 non-corner sites.
aligned=[]
for pref in ('03','09'):
    a=rec.mul(Astate,dec(pref))
    for i,r in enumerate(out):
        y=bytes.fromhex(r['target'])
        matches=[g for g in G if image(y,g)[24:]==a[24:]]
        if not matches:continue
        assert len({image(y,g) for g in matches})==1
        g=matches[0];u=word(dec(r['scramble']),g)
        start=image(rec.F[r['start_frame']],g);x=image(y,g)
        assert rec.mul(start,u)==x and x[24:]==a[24:] and x[:24]!=a[:24]
        check(x,rec.undo(u),25)
        aligned.append(dict(group=pref,original_prefix=r['prefix'],target=x.hex(),scramble=enc(u),start_frame=rec.F.index(start),transport=G.index(g),A_control=a.hex(),A_solution=bank[a][1]))
assert Counter(row['group'] for row in aligned)=={'03':3,'09':3} and len({v['target'] for v in aligned})==6
for group in ('03','09'):
    sub=[v for v in aligned if v['group']==group]
    print('Same noncorner sites as A+'+group,[(v['original_prefix'],v['start_frame']) for v in sub])
(here/'B-aligned.json').write_text(json.dumps(aligned,indent=2)+'\n')
# Supply inputs with the project's solved (frame zero) convention.
from single_target import read_case
for item in aligned:
    x=bytes.fromhex(item['target']);u=dec(item['scramble']);frame=rec.F[item['start_frame']]
    # Change the goal frame by pure recolouring when needed; words remain valid.
    h=next(g for g in G if g[0]==bytes(range(60)) and image(frame,g)==rec.S)
    base=image(x,h)
    assert rec.mul(rec.S,u)==base
    tag='B'+item['original_prefix']
    dst=here/(tag+'.tsv')
    dst.write_text(tag+'\t'+base.hex()+'\t'+enc(u)+'\n')
    assert read_case(dst)[1]==base
    assert enters(base)
    item.update(solved_frame_tsv=dst.name,solved_frame_target=base.hex(),recolor=G.index(h))
(here/'B-aligned.json').write_text(json.dumps(aligned,indent=2)+'\n')
print('All six normalized targets pass single_target.read_case and selected membership')
