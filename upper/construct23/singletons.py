"""Positive-only local search for remaining singleton gaps."""
import subprocess
import os
import sys
from pathlib import Path
from short_receipts import ROOT, frames, play
sys.path.insert(0,str(ROOT/'upper'))
from sticker_bridge import first, second, initial, places, normals, colours
from convert import project, native
import stickers32
from neighbor_seeds import ACTIONS

HERE=Path(__file__).resolve().parent

def stickers(s):
    lookup={(0 if i<24 else 1 if i<36 else 2,v):i for i,v in enumerate(initial)}
    from itertools import permutations, product
    transforms=[(perm,sign) for perm in permutations(range(3)) for sign in product((-1,1),repeat=3)
                if all(tuple(sign[k]*n[perm[k]] for k in range(3))==
                       stickers32.NORMALS[native.index(colours[j])]
                       for j,n in enumerate(normals))]
    (perm,sign),=transforms
    order=[]
    for j,point in enumerate(places):
        vals=[abs(point[perm[k]]*sign[k]) for k in range(3)]
        kind=0 if sorted(vals)==[1,1,7] else 1 if sorted(vals)==[1,4,4] else 2
        axis=vals.index(min(vals) if kind==1 else max(vals))
        face=native.index(colours[j//9])
        order.append(9*face+3*kind+axis)
    assert sorted(order)==list(range(72))
    out=[None]*72
    for i,v in enumerate(s):
        kind=0 if i<24 else 1 if i<36 else 2
        j=lookup[kind,v]
        for table in (first,second):
            colour=colours[table[j]//9]
            out[order[table[i]]]=native.index(colour)
    assert None not in out
    raw=''.join(map(str,out))
    assert project(list(map(int,raw)))==s
    return raw

def normalize(raw):
    from itertools import permutations,product
    from math import prod
    from operator import itemgetter
    points=stickers32.POINTS
    index={v:i for i,v in enumerate(points)}
    front=[i for i,v in enumerate(points) if i%9<3 and v[0]==7]
    assert len(front)==4
    turns=stickers32.moves()
    for perm in permutations(range(3)):
        parity=(-1)**sum(perm[i]>perm[j] for i in range(3) for j in range(i+1,3))
        for sign in product((-1,1),repeat=3):
            if parity*prod(sign)!=1: continue
            p=[index[tuple(sign[k]*v[perm[k]] for k in range(3))] for v in points]
            rotated=''.join(raw[p[i]] for i in range(72))
            if not all(rotated[i]==str(i//9) for i in front): continue
            # Map a turn in the rotated frame back to the original frame.
            back={}
            for name,q in turns.items():
                matches=[n for n,r in turns.items()
                         if all(p[q[i]]==r[p[i]] for i in range(72))]
                assert len(matches)==1
                back[name]=matches[0]
            return rotated,back
    raise ValueError('no fixed-corner orientation')

def targets():
    corners=sorted(__import__('model').corner_tree())
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]
    known={tuple(map(int,l.split()[:2])) for n in ('extend_gaps.tsv','wave_gaps.tsv')
           for l in (HERE/n).open()}
    for hitfile in HERE.glob('*_hits.tsv'):
        known.update(tuple(map(int,l.split()[:2])) for l in hitfile.open())
    wanted=int(os.environ.get('FTO_GAPS','1'))
    for row,parts in enumerate(rows):
        missing=[int(i) for i in parts[3:] if (row,int(i)) not in known]
        if len(missing)==wanted:
            for i in missing:
                yield row,i,corners[i]+bytes.fromhex(parts[0])

def main():
    selected=set(map(int,sys.argv[1:])) if len(sys.argv)>1 else None
    proc=subprocess.Popen([str(ROOT/'upper/target/release/target-cpu'),
                           os.environ.get('FTO_TABLES','--in-memory'),'2',
                           os.environ.get('FTO_MILLISECONDS','3000')],stdin=subprocess.PIPE,
                           stdout=subprocess.PIPE,text=True,bufsize=1)
    assert proc.stdout.readline().strip()=='ready'
    found=[]
    for row,i,s in targets():
        if selected is not None and row not in selected: continue
        raw,back=normalize(stickers(s))
        proc.stdin.write(raw+'\n');proc.stdin.flush()
        line=proc.stdout.readline().rstrip('\n')
        prefix,word=line.split('\t')
        assert prefix==raw
        if word:
            from convert import move
            w=tuple(move(back[m]) for m in word.split())
            assert len(w)<=23 and play(s,w) in frames
            from audit_rows import physical_play, physical_maps
            end=physical_play(bytes(map(int,stickers(s))),w,physical_maps())
            goals={bytes(stickers32.SOLVED[j] for j in p) for p in stickers32.frames()}
            assert end in goals
            found.append((row,i,''.join(format(m,'x') for m in w)))
        print('row',row,'found',bool(word),flush=True)
    proc.stdin.close()
    proc.wait()
    if found:
        default='singleton_hits.tsv' if int(os.environ.get('FTO_GAPS','1'))==1 else 'doubleton_hits.tsv'
        with (HERE/os.environ.get('FTO_OUT',default)).open('w') as f:
            for row,i,w in found: print(row,i,w,sep='\t',file=f)
    print('verified hits',len(found),'timeouts are unknown')

if __name__=='__main__': main()
