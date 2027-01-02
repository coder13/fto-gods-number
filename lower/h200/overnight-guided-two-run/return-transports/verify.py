"""Independently replay transported sample witnesses and check their packed indices."""
from pathlib import Path
import json,os,sys,time
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import solved,frames,play,undo,step,group_actions
from global_checker_route import A,End
from global_checker_guard_slice_seeds import S,transform
from extend23 import check,rename
import argparse
parser=argparse.ArgumentParser()
parser.add_argument("--source",default="cheap6")
parser.add_argument("--samples",default="transport-samples.tsv")
parser.add_argument("--output",default="verification.json")
args=parser.parse_args()
t=time.monotonic()
def word(s):return [] if s=="-" else [int(c,16) for c in s]
source={}
for line in (root/(args.source+".samples.tsv")).read_text().splitlines():
    fr,w,l,r,h,ix,cost,side=line.split()
    fr,ix,cost=map(int,(fr,ix,cost));u=word(w)+word(l)+word(r)
    if ix not in source or cost<source[ix][0]:
        source[ix]=(cost,bytes.fromhex(h),u,fr)
colors=(36,37,38,41)
digit={c:i for i,c in enumerate(colors)}
codes=[]
from itertools import combinations
for a in combinations(range(12),3):
    rest=tuple(i for i in range(12) if i not in a)
    for b in combinations(rest,3):
        rem=tuple(i for i in rest if i not in b)
        for c in combinations(rem,3):
            codes.append(sum(1<<(2*i) for i in b)+sum(2<<(2*i) for i in c)+
                         sum(3<<(2*i) for i in rem if i not in c))
rank={v:i for i,v in enumerate(sorted(codes))}
corners=sorted(step(solved,p)[:24] for p in End(A).core)
ci={v:i for i,v in enumerate(corners)}
group=group_actions()
body=bytes(24)+bytes.fromhex((root.parent/"batch-edge/body.hex").read_text())
rows=[]
for line in (root/args.samples).read_text().splitlines():
    ix,dest,tier,gi,w,p0,c0=line.split()
    ix,dest,tier,gi=map(int,(ix,dest,tier,gi))
    cost,x,u,fr=source[ix];v=word(w);p,c=group[gi]
    assert len(u)==cost and play(frames[fr],u)==x
    y=transform(play(x,v),p,c)
    assert y==transform(x,bytes.fromhex(p0),bytes.fromhex(c0))
    sol=rename(p,undo(u+v));assert len(sol)<=23
    assert len(sol)<=(21 if tier==3 else 22 if tier==2 else 23)
    check(y,sol,23)
    assert y[24:36]==body[24:36] and bytes(y[j] for j in S[0])==bytes(body[j] for j in S[0])
    code=sum(digit[y[j]]<<(2*k) for k,j in enumerate(S[1]))
    assert rank[code]*11520+ci[y[:24]]==dest
    rows.append(dict(source=ix,destination=dest,tier=tier,charged_length=len(sol)))
out=dict(dual_replayed=len(rows),seconds=time.monotonic()-t,rows=rows)
(root/args.output).write_text(json.dumps(out,indent=2)+"\n")
print("dual replayed",len(rows),"in",out["seconds"],flush=True)
