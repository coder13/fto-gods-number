"""Find explicit words missing from a partial full-family reconstruction."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
from short_receipts import ROOT, frames, play
from model import corner_tree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from singletons import stickers, normalize
from family_proofs import gap_rows
from convert import move
from audit_rows import physical_play, physical_maps
import stickers32

HERE=Path(__file__).resolve().parent

def main(partial,ids,output):
    rows=gap_rows()
    only={tuple(map(int,x.split(':'))) for x in os.environ.get('FTO_ONLY','').split(',') if x}
    corners=sorted(corner_tree())
    with output.open('x',buffering=1) as out:
        proc=subprocess.Popen([str(ROOT/'upper/target/release/target-cpu'),
                               os.environ.get('FTO_TABLES','--in-memory'),'1',
                               os.environ.get('FTO_MILLISECONDS','90000')],
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
        assert proc.stdout.readline().strip()=='ready'
        goals={bytes(stickers32.SOLVED[j] for j in p) for p in stickers32.frames()}
        found=missed=0
        for row in ids:
            path=partial/(rows[row][0]+'.txt')
            words=path.read_text().splitlines()
            assert words[0]=='FTO1 '+rows[row][0] and len(words)==11521
            for i,w in enumerate(words[1:]):
                if w!='?' or (only and (row,i) not in only): continue
                s=corners[i]+bytes.fromhex(rows[row][0])
                raw,back=normalize(stickers(s))
                proc.stdin.write(raw+'\n');proc.stdin.flush()
                prefix,word=proc.stdout.readline().rstrip('\n').split('\t')
                assert prefix==raw
                if not word:
                    missed+=1
                    print('unknown',row,i,flush=True)
                    continue
                sol=tuple(move(back[m]) for m in word.split())
                assert len(sol)<=23 and play(s,sol) in frames
                assert physical_play(bytes(map(int,stickers(s))),sol,physical_maps()) in goals
                print(s.hex(),''.join(format(m,'x') for m in sol),sep='\t',file=out)
                found+=1
                print('verified',row,i,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
        print('found',found,'unknown',missed,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('partial',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('rows',type=int,nargs='+')
    a=p.parse_args()
    main(a.partial,a.rows,a.output)
