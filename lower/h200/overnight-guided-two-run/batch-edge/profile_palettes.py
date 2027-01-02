"""Stratify exact packed coverage by a cheap, reusable center projection."""
from collections import Counter,defaultdict,deque
from itertools import combinations
from pathlib import Path
import json,struct,sys,time
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
project=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(project))
from model import moves,frames
from global_checker_guard_slice_seeds import S
t=time.monotonic()
sites=S[1]
colors=(36,37,38,41)
assert len(sites)==12 and all(tuple(sites[i:i+3])==tuple(range(sites[i],sites[i]+3)) for i in range(0,12,3))
digit={c:i for i,c in enumerate(colors)}
def code(values):
    return sum(digit[c]<<(2*i) for i,c in enumerate(values))
codes=[]
slots=tuple(range(12))
for a in combinations(slots,3):
    rest=tuple(i for i in slots if i not in a)
    for b in combinations(rest,3):
        rem=tuple(i for i in rest if i not in b)
        for c in combinations(rem,3):
            v=sum(1<<(2*i) for i in b)+sum(2<<(2*i) for i in c)
            d=tuple(i for i in rem if i not in c)
            v+=sum(3<<(2*i) for i in d)
            codes.append(v)
codes.sort()
assert len(codes)==len(set(codes))==369600
rank={v:i for i,v in enumerate(codes)}
luts=[]
for m in moves:
    src=[sites.index(m[j]) for j in sites]
    tab=[[0]*256 for _ in range(3)]
    for out,j in enumerate(src):
        for v in range(256):tab[j//4][v]|=((v>>(2*(j%4)))&3)<<(2*out)
    luts.append(tab)
def act(v,tab):
    return tab[0][v&255]|tab[1][(v>>8)&255]|tab[2][v>>16]
goal={code([f[j] for j in sites]) for f in frames}
assert len(goal)==12
dist=bytearray([255])*len(codes)
q=deque()
for v in goal:dist[rank[v]]=0;q.append(v)
while q:
    v=q.popleft();d=dist[rank[v]]+1
    for tab in luts:
        u=act(v,tab);i=rank[u]
        if dist[i]==255:dist[i]=d;q.append(u)
assert 255 not in dist
data=(root/"d7-v-d8-profiles.u16").read_bytes()
assert len(data)==len(codes)*12
groups={k:defaultdict(lambda:dict(palettes=0,base=[0]*3,union=[0]*3,full=[0]*3,
    min=[11520]*3,max=[0]*3)) for k in ("center_distance","monochrome_faces","nearest_goal_hamming")}
for i,v in enumerate(codes):
    d=dist[i]
    mono=sum(len({(v>>(2*j))&3 for j in range(k,k+3)})==1 for k in range(0,12,3))
    hd=min((((v^g)|((v^g)>>1))&0x555555).bit_count() for g in goal)
    row=struct.unpack_from("<6H",data,12*i)
    for name,key in (("center_distance",d),("monochrome_faces",mono),("nearest_goal_hamming",hd)):
        g=groups[name][key];g["palettes"]+=1
        for z in range(3):
            a,b=row[2*z:2*z+2]
            assert a<=b<=11520
            g["base"][z]+=a;g["union"][z]+=b;g["full"][z]+=b==11520
            g["min"][z]=min(g["min"][z],b);g["max"][z]=max(g["max"][z],b)
report=dict(scope="Fixed edge and fixed named palette only. Free-side center distance is an exact projection lower bound, not full-state distance.",
    thresholds=[21,22,23],distance_histogram=dict(sorted(Counter(dist).items())),
    groups={k:dict(sorted(v.items())) for k,v in groups.items()},seconds=time.monotonic()-t)
for name,rows in groups.items():
    assert sum(g["palettes"] for g in rows.values())==369600
    assert [sum(g["union"][z] for g in rows.values()) for z in range(3)]==[
        sum(struct.unpack_from("<6H",data,12*i)[2*z+1] for i in range(369600)) for z in range(3)]
(root/"d7-v-d8-center-profile.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(dict(distance_histogram=report["distance_histogram"],
    by_center_distance=report["groups"]["center_distance"],seconds=report["seconds"]),indent=2))
