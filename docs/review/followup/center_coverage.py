"""Exact selected-frame union for a finite center bank at displayed additive costs."""
from pathlib import Path
import os,sys,json,gzip
from collections import defaultdict,Counter
from operator import itemgetter
here=Path(__file__).resolve().parent
H=Path(os.getenv('FTO_H200',str(Path(__file__).resolve().parents[3]/'lower/h200')))
D=H/'center-fibers-audit/side-center-cycles'
sys.path[:0]=[str(H),str(D)]
from model import identity,frames,moves,play,undo,step
from extend23 import check
from profile_bank import anchor_bounds,SIDE
bank=json.loads((here/'center-bridge.json').read_text())
zs=[bytes.fromhex(o['representative']) for r in json.loads((H/'results/global-checker-guard-selected-slices.json').read_text())['rows'] for o in r['color_orbits']]
assert len(set(zs))==24
sel=itemgetter(*SIDE)
def decode(w):return tuple(int(m,16) for m in w)
def encode(w):return ''.join(format(m,'x') for m in w)
def inverse(p):return bytes(p.index(j) for j in identity)
maps=[itemgetter(*(SIDE.index(m[i]) for i in SIDE)) for m in moves]
opp={}
for i in range(8):
    opp[i],=[j for j in range(8) if i!=j and step(moves[i],moves[j])==step(moves[j],moves[i])]
nxt={f:[m for m in range(16) if f==-1 or (m%8!=f and not (f>m%8 and opp[f]==m%8))] for f in range(-1,8)}
# Reverse-index only affordable tails. Depth >2 is useful for the new <=21 case.
lookup=[defaultdict(list) for i in range(6)]
for row in bank:
    p=identity[:36]+bytes.fromhex(row['centers']);q=inverse(p)
    new,old=decode(row['word']),decode(row['prior'])
    assert play(identity,new)==play(identity,old)==p and len(new)<len(old)
    for j,z in enumerate(zs):
        need=tuple(z[SIDE.index(q[i])] for i in SIDE)
        for d in range(max(3,22-len(new))):
            lookup[d][need].append((j,new,old))
scopes=['prior2_23','new2_23','prior2_21','new2_21','new5_21']
hits={k:{} for k in scopes}
visited=Counter()
def visit(f,palette,word):
    d=len(word);visited[d]+=1
    for j,new,old in lookup[d].get(palette,()):
        w=word+new
        x=play(frames[f],w)
        assert bytes(sel(x))==zs[j]
        def enter(k,v):
            if x not in hits[k] or len(hits[k][x][2])>len(v):hits[k][x]=(j,f,v)
        if d<=2:
            enter('new2_23',w)
            if len(w)<=21:enter('new2_21',w)
            if d+len(old)<=23:enter('prior2_23',word+old)
            if d+len(old)<=21:enter('prior2_21',word+old)
        if len(w)<=21:enter('new5_21',w)
    if d==5:return
    for m in nxt[word[-1]%8 if d else -1]:
        visit(f,maps[m](palette),word+(m,))
for f,frame in enumerate(frames):visit(f,sel(frame),())
assert [visited[d] for d in range(6)]==[12*n for n in [1,16,208,2688,34752,449280]]
old=json.loads((D/'profile.json').read_text())
assert [sum(i==r['slice'] for i,_,_ in hits['prior2_23'].values()) for r in old['rows']]==[r['distinct_states'] for r in old['rows']]
assert hits['prior2_23'].keys()<=hits['new2_23'].keys() and hits['new2_21'].keys()<=hits['new5_21'].keys()
bad=bytes.fromhex(json.loads((here/'B03-forced.json').read_text())[0]['destination'])
summary=dict(anchors=dict(visited),capacity=anchor_bounds(bank,zs))
lines=[]
for k,h in hits.items():
    stat=Counter();count=Counter()
    for x,(j,f,w) in sorted(h.items()):
        stat[len(w)]+=1;count[j]+=1
        assert check(x,undo(w),int(k[-2:]))==frames[f]
        lines.append(f'{k}\t{j}\t{x.hex()}\t{encode(undo(w))}\n')
    summary[k]=dict(distinct=len(h),costs=dict(stat),slices=[count[i] for i in range(24)],contains_B03=bad in h)
    print(k,len(h),dict(stat),'slices',len(count),'B03',bad in h)
summary['new5_21_intersection_prior2_23']=len(hits['new5_21'].keys()&hits['prior2_23'].keys())
print('overlap new5_21 with prior2_23',summary['new5_21_intersection_prior2_23'])
(here/'center-coverage.json').write_text(json.dumps(summary,indent=2)+'\n')
(here/'center-coverage.tsv.gz').write_bytes(gzip.compress(''.join(lines).encode(),mtime=0))
