"""Check sampled costed kernel triples against both physical move models."""
from pathlib import Path
import itertools,json,os,sys,time
root=Path(__file__).resolve().parent
project=Path(os.environ.get("FTO_PROJECT",root.parents[1]))
sys.path.insert(0,str(project))
from model import solved,identity,play,undo
from extend23 import check
from global_checker_guard_slice_seeds import S
t=time.monotonic();gens=[]
for line in (root/"edge-kernel.tsv").read_text().splitlines():
    d,w,h=line.split();p=bytes.fromhex(h)
    if any(solved[p[j]]!=solved[j] for j in S[0]):continue
    word=[] if w=="-" else [int(c,16) for c in w]
    assert len(word)==int(d) and play(identity,word)==p
    gens.append((int(d),word))
gens.sort(key=lambda z:z[0])
raw=(root/"kernel-corner-ids.bin").read_bytes()
assert len(raw)==11520*24
corners=[raw[i:i+24] for i in range(0,len(raw),24)]
assert len(set(corners))==11520
colors=(36,37,38,41);digit={c:i for i,c in enumerate(colors)}
codes=[]
for a in itertools.combinations(range(12),3):
    rest=tuple(i for i in range(12) if i not in a)
    for b in itertools.combinations(rest,3):
        rem=tuple(i for i in rest if i not in b)
        for c in itertools.combinations(rem,3):
            codes.append(sum(1<<(2*i) for i in b)+sum(2<<(2*i) for i in c)+
                         sum(3<<(2*i) for i in rem if i not in c))
rank={v:i for i,v in enumerate(sorted(codes))}
n=0
for line in (root/"kernel-three-samples.tsv").read_text().splitlines():
    a,b,c,co,pa,d=map(int,line.split())
    word=gens[a][1]+gens[b][1]+gens[c][1]
    assert len(word)==d<=18
    x=play(solved,word)
    assert x[24:36]==solved[24:36] and all(x[j]==solved[j] for j in S[0])
    assert x[:24]==corners[co]
    code=sum(digit[x[j]]<<(2*k) for k,j in enumerate(S[1]))
    assert rank[code]==pa
    check(x,undo(word),18);n+=1
assert n>0
out=dict(dual_replayed=n,generators=len(gens),seconds=time.monotonic()-t,
         scope="At most three frozen kernel words from solved; validates sampled states and indices.")
(root/"kernel-three-verification.json").write_text(json.dumps(out,indent=2)+"\n")
print(out)
