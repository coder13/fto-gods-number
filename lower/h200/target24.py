"""Prioritize families containing many fixed positions with 24-turn words.

Input is the extracted fixed25 archive. Only verified shorter solutions
can eliminate individual starts. The output queue is a heuristic, never
an input to a proof of exclusion.
"""
from collections import Counter,defaultdict
from pathlib import Path
import argparse
from model import require,play,step,frames,solved
from positive import convert,stickers32
from run import parse


def build(a):
    turns=stickers32.moves()
    rots=list(stickers32.frames())
    goals={step(stickers32.SOLVED,r) for r in rots}
    targets={raw:(int(i),key) for raw,i,key in
             (s.split() for s in (a.source/'starts').read_text().splitlines())}
    require(len(targets)==14388,'input set')
    bodies={i:play(solved,parse(line.split()[2]))[24:] for i,line in
            enumerate((a.source/'extra8').read_text().splitlines(),31)}
    def read(file,limit):
        for line in file.read_text().splitlines():
            raw,text=line.split('\t')
            require(raw in targets,'unknown input')
            tokens=text.split()
            require(len(tokens)<=limit,'wrong budget')
            if limit==25 and len(tokens)!=24: continue
            i,key=targets[raw]
            x=bytes(map(int,raw))
            want=bytes.fromhex(key)+bodies[i]
            require(any(convert.project(step(x,r))==want for r in rots),'wrong body')
            y=x
            for token in tokens: y=step(y,turns[token])
            s,w,f=convert.record(line)
            require(y in goals and play(s.to_bytes(60,'little'),w)==frames[f],'solution')
            yield raw
    shorter=set()
    for f in a.shorter: shorter.update(read(f,23))
    done=set()
    for log in a.audit:
        for line in log.read_text().splitlines():
            if ') verified 11520 distinct positions,' in line:
                done.add(int(line.split(',')[0][1:]))
    by=defaultdict(list)
    count=removed=0
    for raw in read(a.source/'solved25.tsv',25):
        count+=1
        i,key=targets[raw]
        if i in done or raw in shorter:
            removed+=1
            continue
        by[i].append(f'{raw} {i} {key}')
    hard=Counter()
    if a.hard:
        hard.update(int(s.split()[1]) for s in a.hard.read_text().splitlines())
    ids=sorted(by,key=lambda i:(-len(by[i]),-hard[i],i))
    require(count==4481,'incomplete screen')
    a.dest.mkdir(exist_ok=True)
    (a.dest/'jobs').write_text(' '.join(map(str,ids))+'\n')
    (a.dest/'targets').write_text(''.join(s+'\n' for i in ids for s in by[i]))
    print('24-turn words',count,'removed',removed,'candidates',count-removed,'families',len(ids))
    for n in (10,25,50,100,150): print(n,'families cover',sum(len(by[i]) for i in ids[:n]))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--shorter',nargs='*',type=Path,default=[])
    ap.add_argument('--audit',nargs='*',type=Path,default=[])
    ap.add_argument('--hard',type=Path)
    build(ap.parse_args())
