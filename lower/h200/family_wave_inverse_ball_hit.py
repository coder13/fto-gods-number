"""Replay the sole frozen inverse-ball overlap witness."""
import argparse,json
from pathlib import Path
from extend23 import check,rename
from family_wave_mixed_paired import Group,entries
from family_wave_mixed_incidence_verify import mul,inv
from global_checker_fixed13_ceiling import SIDE_A,SIDE_B,conjugate
from global_checker_route import A,B,End
from model import group_actions,identity,play,rotations,solved,step,undo,require
p=argparse.ArgumentParser()
for n in ('receipts','paired','prefix4','multi','inputs','log'):p.add_argument(n,type=Path)
a=p.parse_args();rows=entries(a.receipts)
old=[r for f in (a.prefix4,a.multi) for r in json.loads(f.read_text())['records']]
old += json.loads(a.paired.read_text())['certificates']
sy=group_actions()
keep=[(p,c) for p,c in sy if {conjugate(p)[m]%8 for m in B}==SIDE_B]
p0,c0=next((p,c) for p,c in sy if {conjugate(p)[m]%8 for m in A}==SIDE_B)
roots=[r[0][0] for r in rows]+[step(c0,step(mul(rows[r['root']][0][0],rotations[r['rotation']]),p0)) for r in old]
data=json.loads((a.inputs/'provenance.json').read_text())
raw=(a.inputs/'gi').read_bytes();gA,gB=Group(A),Group(B);ea,eb=End(A),End(B)
hits=[l.split()[1:] for l in a.log.read_text().splitlines() if l.startswith('witness ')]
for w,i,side,row,sym in hits:
 w,i,row,sym=map(int,(w,i,row,sym))
 word=[int(c,16) for c in data['words'][w]]
 gi=raw[60*i:60*i+60];g=inv(gi)
 ci={p[:24]:j for j,p in enumerate(ea.core)};ti={p[24:36]:j for j,p in enumerate(ea.trit)}
 c,t=ci[g[:24]],ti[g[24:36]];v=ea.path(81*c+t)
 require(play(identity,v)==g and len(v)<=10,'A path')
 x=mul(mul(solved,gi),inv(play(identity,word)))
 require(check(x,word+v)==solved,'inverse solution')
 y=x if side=='B' else step(c0,step(x,p0))
 p,c=keep[sym];z=step(c,step(roots[row],p))
 action=gB.action(z,y)
 require(action is not None,'old block membership')
 ci,ti,_=action;require(play(z,eb.path(81*ci+ti))==y,'B path')
 print('verified',w,i,side,row,sym,'B action',ci,ti)
require(len(hits)==1,'expected frozen hit')
