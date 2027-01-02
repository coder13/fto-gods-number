"""Experiment with short substitutions on pilot solutions. Positive evidence only."""
import argparse
from collections import Counter
from pathlib import Path
from subprocess import Popen, PIPE
from time import monotonic

from model import (allow, close_corners, corner_tree, frames, moves, play,
                   require, solved, step, undo)
from pilot_rows import load_rows
from positive import convert, stickers32
from run import fmt, parse


def start(proc):
    for row in [*moves, *frames, allow]:
        print(*row, file=proc.stdin)
    proc.stdin.flush()
    line=proc.stdout.readline().split()
    require(len(line)==2 and line[0]=='ready','worker init')
    return int(line[1])


def propose(proc,body,words,limit):
    print(len(words),limit,file=proc.stdin)
    for key,word in words.items():
        end=play(bytes.fromhex(key)+body,word)
        print(frames.index(end),fmt(word),file=proc.stdin)
    proc.stdin.flush()
    count=0
    for line in proc.stdout:
        if line=='done\n':
            return
        frame,raw,before,after=line.split()
        count+=1
        require(count<=limit and 0<=int(frame)<12,'worker output')
        yield int(frame),parse(raw),(int(before),int(after))
    raise ValueError('truncated output')


def geometry():
    geo={convert.move(m):(m,p) for m,p in stickers32.moves().items()}
    goals={convert.project(x):x for r in stickers32.frames()
           for x in [step(stickers32.SOLVED,r)]}
    require(set(goals)==set(frames) and len(geo)==16,'sticker model')
    return geo,goals


def replay(geo,goals,body,frame,word):
    require(0<=frame<12 and len(word)<=23,'frame or length')
    goal=frames[frame]
    x=play(goal,undo(word))
    require(x[24:]==body and x[:24] in corner_tree() and play(x,word)==goal,
            'wrong native start')
    y=goals[goal]
    for m in undo(word):
        y=step(y,geo[m][1])
    require(convert.project(y)==x,'wrong physical start')
    raw=''.join(map(str,y))
    for m in word:
        y=step(y,geo[m][1])
    require(y==goals[goal],'failed physical replay')
    return x[:24].hex(),raw+'\t'+' '.join(geo[m][0] for m in word)


def run(proc,a,base,index,geo,goals):
    t=monotonic()
    body=play(solved,parse(base))[24:]
    words={}
    for seed in a.seed:
        for depth in (22,23):
            folder=seed/f'axis{index}.{depth}'
            if (folder/'plan.json').exists():
                _,hits=load_rows(folder,base,depth)
                for key,w in hits.items():
                    if key not in words or len(w)<len(words[key]):
                        words[key]=w
    require(words,'no seed words')
    covered=close_corners(base,words)
    t1=monotonic()
    sizes=Counter()
    out={}
    for frame,word,pair in propose(proc,body,words,a.limit):
        key,line=replay(geo,goals,body,frame,word)
        sizes[pair]+=1
        if key not in covered and (key not in out or len(word)<out[key][0]):
            out[key]=(len(word),line)
    new=close_corners(base,out)-covered
    if a.dest:
        a.dest.mkdir(exist_ok=True,parents=True)
        with (a.dest/f'axis{index}.tsv').open('x') as f:
            for _,line in sorted(out.values()):
                print(line,file=f)
    print(index,'seeds',len(words),'covered',len(covered),'tested',sum(sizes.values()),
          'new',len(new),'remaining',11520-len(covered)-len(new),
          'read_s',round(t1-t,3),'rewrite_s',round(monotonic()-t1,3),
          'edits',dict(sizes),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('engine',type=Path)
    ap.add_argument('catalogue',type=Path)
    ap.add_argument('indices',type=int,nargs='+')
    ap.add_argument('--seed',type=Path,nargs='+',required=True)
    ap.add_argument('--width',type=int,choices=range(1,7),default=5)
    ap.add_argument('--limit',type=int,default=10000)
    ap.add_argument('--dest',type=Path)
    args=ap.parse_args()
    require(__debug__ and args.limit>=0,'options')
    bases={i:r.split()[2] for i,r in enumerate(args.catalogue.read_text().splitlines(),31)}
    geometry_data=geometry()
    with Popen([args.engine.resolve(),str(args.width)],stdin=PIPE,stdout=PIPE,text=True) as worker:
        try:
            t0=monotonic()
            print('actions',start(worker),'setup_s',round(monotonic()-t0,3),flush=True)
            for i in args.indices:
                run(worker,args,bases[i],i,*geometry_data)
            worker.stdin.close()
            require(not worker.stdout.read() and worker.wait()==0,'worker failure')
        finally:
            if worker.poll() is None:
                worker.kill()
