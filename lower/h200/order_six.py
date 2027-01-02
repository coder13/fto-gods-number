"""Target exactly the residual order-six state orbits. Positive words only."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
from pathlib import Path
import subprocess
from audit_rows import physical_maps, physical_play
from cpu_assist import checked, position
from fixed_rows import fixed
from model import frames, group_actions, play, require, solved, step, undo
from pair_walk_order import score
from pair_walk_six import generate
from positive import convert, stickers32
from run import fmt, parse
from symmetric import realize

ROOT=Path(__file__).resolve().parent/'results'


def targets():
    # An order-six full stabilizer inside a body of order six must be
    # the entire body stabilizer. Each fixed corner is its own orbit.
    seen=set()
    queue=[]
    for b,rows in generate():
        images={step(c,step(solved[:24]+b,p[24:])) for p,c in group_actions()}
        require(len(images)==96 and min(images) not in seen,'repeated or non-six body')
        body=min(images)
        seen.add(body)
        x=solved[:24]+body
        H=[(p,c) for p,c in group_actions() if step(c,step(x,p[24:]))==body]
        C=frozenset.intersection(*(fixed(a) for a in H))
        require(len(H)==6 and len(C)==len(rows),'changed fixed corner count')
        if C:
            s=score(x,-1,23)
            queue.extend((s,body,r) for r in C)
    require(len(seen)==2114 and len(queue)==11876,'incomplete order-six queue')
    states=[r+b for s,b,r in sorted(queue)]
    require(sha256(b''.join(states)).hexdigest()==
            '76b0e2fc3266c171c9ab0ee0ca15604346f2663e1999302f181c6e89c11b2dab',
            'changed target order')
    return states


def audit(queue,lines):
    accepted={}
    goals={convert.project(y):y for p in stickers32.frames() for y in [step(stickers32.SOLVED,p)]}
    geo=physical_maps()
    for line in lines:
        idx,key,text=line.strip().split('\t')
        i=int(idx)
        require(0<=i<len(queue) and i not in accepted and key==queue[i].hex(),'wrong case')
        w=parse(text)
        g=play(queue[i],w)
        require(len(w)<=23 and g in frames,'native replay')
        y=physical_play(goals[g],undo(w),geo)
        require(convert.project(y)==queue[i] and physical_play(y,w,geo)==goals[g],'sticker replay')
        accepted[i]=w
    return accepted


def pilot(queue):
    """Only direct native and physical replays can admit a transferred word."""
    from inverse_six_test import partners,transfer
    with gzip.open(ROOT/'order-six.tsv.gz','rt') as f:
        accepted=audit(queue,f)
    require(len(accepted)==80 and max(accepted)<512,'changed raw pilot')
    links=partners(queue)
    lines=[]
    for i,w in accepted.items():
        if i in links and links[i][0] not in accepted:
            j,v=transfer(queue,i,w,links[i])
            lines.append(f'{j}\t{queue[j].hex()}\t{fmt(v)}')
    new=audit(queue,lines)
    require(not new.keys()&accepted.keys(),'duplicate transfer')
    require(set(new)=={394,439,438,434},'changed inverse partners')
    return accepted|new


def search(queue,binary,ms,start,count,path):
    require(ms>0 and count>0 and 0<=start<start+count<=len(queue),'invalid limits')
    with path.open('x') as out, subprocess.Popen([str(binary.resolve()),'--in-memory','2',str(ms)],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        require(p.stdout.readline().strip()=='ready','CPU startup')
        prev=None
        hits=0
        for i in range(start,start+count):
            x=queue[i]
            if x[24:]!=prev:
                base=realize(x)
                prev=x[24:]
            key=x[:24].hex()
            raw=position(base,key)
            print(raw,file=p.stdin,flush=True)
            received,word=p.stdout.readline().rstrip('\n').split('\t')
            require(raw==received,'stale reply')
            if word:
                w=checked(base,key,raw,word)[key]
                print(i,x.hex(),fmt(w),sep='\t',file=out,flush=True)
                hits+=1
            if (i+1-start)%64==0: print('attempts',i+1-start,'hits',hits,flush=True)
        p.stdin.close()
        require(p.wait()==0,'CPU search failed')


def report(queue,lines):
    hits=audit(queue,lines)
    print('verified',len(hits),'of',len(queue),'order-six classes, lengths',
          sorted(Counter(map(len,hits.values())).items()),'remaining',len(queue)-len(hits))
    return hits


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--helper',type=Path)
    p.add_argument('--ms',type=int,default=200)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--count',type=int,default=512)
    p.add_argument('--file',type=Path,default=ROOT/'order-six.tsv.gz')
    a=p.parse_args()
    q=targets()
    print('queue',len(q),sha256(b''.join(q)).hexdigest(),flush=True)
    if a.helper:
        require(a.file.suffix=='.tsv','use a fresh .tsv for search')
        search(q,a.helper,a.ms,a.start,a.count,a.file)
    if not a.helper and a.file==ROOT/'order-six.tsv.gz':
        hits=pilot(q)
        print('verified with inverse transfers',len(hits),'remaining',len(q)-len(hits))
        raise SystemExit(0)
    with (gzip.open(a.file,'rt') if a.file.suffix=='.gz' else a.file.open()) as f:
        report(q,f)
