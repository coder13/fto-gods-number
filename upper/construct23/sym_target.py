"""Positive-only search of a target under distinct fixed-corner orientations."""
import argparse
import sys
from pathlib import Path
from short_receipts import ROOT, play, frames, moves
sys.path.insert(0,str(Path(__file__).resolve().parent))
from singletons import stickers, normalize
from neighbor_seeds import ACTIONS, TAIL
from model import corner_tree
from convert import move
from extend_gaps import transform
import subprocess

def main(row,corner,out,ms,limit):
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]
    s=sorted(corner_tree())[corner]+bytes.fromhex(rows[row][0])
    proc=subprocess.Popen([str(ROOT/'upper/target/release/target-cpu'),'--in-memory','2',str(ms)],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    assert proc.stdout.readline().strip()=='ready'
    seen=set()
    try:
        for g,(p,c) in enumerate(ACTIONS):
            x=transform(s,p,c)
            raw,back=normalize(stickers(x))
            if raw in seen: continue
            seen.add(raw)
            # Establish the move mapping on this state independently of the
            # symmetry indexing convention.
            inverse={}
            for m in range(16):
                y=transform(play(s,(m,)),p,c)
                matches=[n for n in range(16) if play(x,(n,))==y]
                assert len(matches)==1
                inverse[matches[0]]=m
            proc.stdin.write(raw+'\n');proc.stdin.flush()
            prefix,word=proc.stdout.readline().rstrip('\n').split('\t')
            assert prefix==raw
            print('orientation',g,'found',bool(word),flush=True)
            if word:
                w=tuple(inverse[move(back[m])] for m in word.split())
                assert len(w)<=23 and play(s,w) in frames
                sys.path.insert(0,str(ROOT/'lower/h200'))
                from extend23 import check
                check(s,w)
                with out.open('x') as f:
                    print(row,corner,''.join(format(m,'x') for m in w),sep='\t',file=f)
                return
            if len(seen)>=limit: break
        print('unknown after',len(seen),'distinct normalized inputs',flush=True)
    finally:
        proc.stdin.close()
        assert proc.wait()==0

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('row',type=int);p.add_argument('corner',type=int)
    p.add_argument('out',type=Path)
    p.add_argument('--ms',type=int,default=15000)
    p.add_argument('--limit',type=int,default=6)
    a=p.parse_args();main(a.row,a.corner,a.out,a.ms,a.limit)
