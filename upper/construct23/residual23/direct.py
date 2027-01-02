"""Positive-only direct CPU baseline on the frozen full-state panel."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'upper/construct23'))
from singletons import stickers, normalize
from short_receipts import play, frames
from convert import move
from extend23 import check

def main(out,tables,ms,ids=None,targets=None):
    selected=set(ids.read_text().split()) if ids else None
    proc=subprocess.Popen([str(ROOT/'upper/target/release/target-cpu'),tables,'2',str(ms)],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    assert proc.stdout.readline().strip()=='ready'
    try:
        with out.open('x',buffering=1) as f:
            for line in (targets or HERE/'targets.tsv').open():
                id,raw=line.split()
                if selected is not None and id not in selected: continue
                s=bytes.fromhex(raw)
                assert len(s)==60 and hashlib.sha256(s).hexdigest()==id
                inp,back=normalize(stickers(s))
                start=time.monotonic()
                proc.stdin.write(inp+'\n');proc.stdin.flush()
                echo,word=proc.stdout.readline().rstrip('\n').split('\t')
                assert echo==inp
                if word:
                    w=tuple(move(back[m]) for m in word.split())
                    assert len(w)<=23 and play(s,w) in frames
                    check(s,w)
                    print(id,''.join(format(m,'x') for m in w),sep='\t',file=f)
                print(id,bool(word),round(time.monotonic()-start,3),flush=True)
    finally:
        proc.stdin.close()
        assert proc.wait()==0

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path);p.add_argument('--tables',required=True)
    p.add_argument('--ms',type=int,default=3000)
    p.add_argument('--ids',type=Path)
    p.add_argument('--targets',type=Path)
    a=p.parse_args()
    main(a.output,a.tables,a.ms,a.ids,a.targets)
