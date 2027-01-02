"""Replay the frozen 48-pair repeated-edge experiment on CPU.
Derived from the research review's repeat.cpp/repeat-check.py. No GPU or network.
"""
import argparse, csv, gzip, hashlib, json, subprocess, sys, time
from collections import Counter
from pathlib import Path
from random import Random
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import moves, frames, group_actions, step, play, solved, identity, corner_tree, undo
from global_checker_route import End, B
from extend23 import inverse, rename, check

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / 'data/family-wave/strip/gpu/pipeline'
# Explicit source path also supports running from a separate checkout.
PLAN = json.loads((HERE/'plan.json').read_text())
PAIRS = json.loads((HERE/'repeat-plan.json').read_text())
BY_ID = {p['id']: p for p in PLAN}
FACES = [[0,1,2,5],[3,4,6,7]]
LANES = [0,1,2,5,8,9,10,13]
ACTIONS = group_actions()
CORNERS = {c:i for i,c in enumerate(sorted(corner_tree()))}
END = End(B)
TRIT_EDGES = [t[24:36] for t in END.trit]

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()

def bodies(edge, seed):
    rng=Random(seed); found=set()
    while len(found)<4096:
        v=bytearray(solved); v[24:36]=edge
        for faces in FACES:
            sites=[36+3*f+j for f in faces for j in range(3)]
            vals=[v[i] for i in sites]; rng.shuffle(vals)
            for i,x in zip(sites,vals):v[i]=x
        found.add(bytes(v[24:]))
    return sorted(found)

def setup_job(job, bs):
    idx,lane,tr=job; z=BY_ID[idx]
    q=bytes(24+((z['edge']>>(4*i))&15) for i in range(12))
    a=LANES[lane]; tw=[m for j,m in enumerate(B) for _ in range(tr//3**j%3)]
    g=play(bytes(24)+q+bytes(24),[a]+tw)[24:36]
    e,h=min((bytes(c[g[i-24]] for i in p[24:36]),h) for h,(p,c) in enumerate(ACTIONS))
    p,c=ACTIONS[h]
    targets=[(i,b) for i,b in enumerate(bs) if b[:12]==e]
    assert len(targets)==4096
    rows=[step(inverse(c),step(bytes(24)+b,inverse(p)))[24:] for _,b in targets]
    assert all(x[:12]==g for x in rows)
    tind=TRIT_EDGES.index(play(identity,tw)[24:36])
    return a,h,targets,rows,q,tind

def fold(tok, a, lane, tail):
    n=tok>>60; f=(tok&((1<<60)-1))>>(4*n)
    w=[(tok>>(4*y))&15 for y in reversed(range(n))]
    original=w[:]; opp=[7,6,3,4][lane%4]; d=a%8
    first=2 if a>=8 else 1; last=0
    for _ in range(2):
        if not w or w[-1]%8 not in (opp,d):break
        u=w.pop()
        if u%8==d:first+=(2 if u>=8 else 1)
        else:last+=(2 if u>=8 else 1)
    if first%3:w.append(d+8*(first%3-1))
    if last%3:
        z=play(identity,[opp+8*(last%3-1)]+tail)
        tail=END.path(81*END.corner[z[:24]]+TRIT_EDGES.index(z[24:36]))
    return f,original,w+tail

def run_pair(pair_id, dest, src, checked, binary):
    begin=time.perf_counter()
    edge_id,jobs,sides,key=PAIRS[pair_id]
    edge=bytes.fromhex(key); seed=20261231 if pair_id==0 else 20261231+pair_id
    bs=bodies(edge,seed)
    details=[setup_job(job,bs) for job in jobs]
    assert sorted(sides)==[0,1]
    data=bytearray(b''.join(moves+frames)+b''.join(END.core))
    for job,(a,h,targets,rows,q,tind) in zip(jobs,details):
        data+=bytes([a])+END.trit[tind]+q+b''.join(rows)
    dest.mkdir(parents=True,exist_ok=False)
    binpath=dest/'input.bin';binpath.write_bytes(data)
    (dest/'bodies.bin.gz').write_bytes(gzip.compress(b''.join(bs),mtime=0))
    paths=[]
    for idx,_,_ in jobs:
        p=src/f'g{idx}.right'
        if idx not in checked:
            checked[idx]=sha(p)
            assert checked[idx]==BY_ID[idx]['raw'],(idx,'source digest')
        paths.append(p)
    prepared=time.perf_counter()
    with (dest/'hits.txt').open('wb') as out,(dest/'scan.log').open('wb') as log:
        subprocess.run([str(binary),str(binpath),*map(str,paths)],stdout=out,stderr=log,check=True)
    scanned=time.perf_counter()
    records={}; counts=Counter()
    with (dest/'hits.txt').open() as f:
        for line in f:
            j,tok,k,t=map(int,line.split()); idx,lane,tr=jobs[j]
            a,h,targets,rows,q,tind=details[j]
            tail=END.path(81*t+tind)
            frame,orig,word=fold(tok,a,lane,tail)
            assert play(frames[frame],orig)[24:36]==q
            pos=play(frames[frame],orig+[a]+tail)
            assert play(frames[frame],word)==pos and pos[24:]==rows[k]
            p,c=ACTIONS[h]; y=step(c,step(pos,p))
            body_id,body=targets[k];assert y[24:]==body
            if len(word)>23:
                counts['over_limit']+=1;continue
            answer=rename(p,undo(word));check(y,answer)
            key=(body_id,CORNERS[y[:24]],j)
            value=(len(answer),''.join(f'{m:x}' for m in answer),y.hex(),idx,tok,t)
            records[key]=min(records.get(key,(999,)),value)
            counts['replayed']+=1
    masks=[bytearray(4096*1440) for _ in jobs]
    with gzip.open(dest/'verified.tsv.gz','wt',newline='') as f:
        out=csv.writer(f,delimiter='\t',lineterminator='\n')
        out.writerow('body corner bank length solution position source token core'.split())
        for (b,c,j),value in sorted(records.items()):
            out.writerow((b,c,j,*value));masks[j][b*1440+c//8]|=1<<(c%8)
    for j,mask in enumerate(masks):
        (dest/f'bank{j}.mask.gz').write_bytes(gzip.compress(mask,mtime=0))
    def pop(mask):return sum(x.bit_count() for x in mask)
    union=bytes(a|b for a,b in zip(*masks))
    inter=bytes(a&b for a,b in zip(*masks))
    touched=[sum(bool(any(union[b*1440:(b+1)*1440])) for b in range(4096))]
    report=dict(pair=pair_id,edge=edge_id,jobs=jobs,sides=sides,seed=seed,
      targets=4096*11520,bank=[pop(m) for m in masks],overlap=pop(inter),union=pop(union),
      bodies_touched=touched[0],bodies_complete=sum(all(x==255 for x in union[b*1440:(b+1)*1440]) for b in range(4096)),
      max_per_body=max(pop(union[b*1440:(b+1)*1440]) for b in range(4096)),
      mask_sha256=[hashlib.sha256(m).hexdigest() for m in masks],
      source_sha256=[checked[j[0]] for j in jobs],counts=dict(counts),
      seconds=dict(preparation=prepared-begin,scan=scanned-prepared,verify_and_export=time.perf_counter()-scanned,total=time.perf_counter()-begin))
    # The native input and raw hit stream are reproducible from the manifest.
    binpath.unlink();(dest/'hits.txt').unlink()
    (dest/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--source',type=Path,default=SRC)
    ap.add_argument('--binary',type=Path,required=True)
    ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int,default=48)
    args=ap.parse_args();checked={}
    args.output.mkdir(parents=True,exist_ok=True)
    for i in range(args.start,args.stop):
        r=run_pair(i,args.output/f'pair-{i:02}',args.source,checked,args.binary)
        print(json.dumps(r),flush=True)

if __name__=='__main__':main()
