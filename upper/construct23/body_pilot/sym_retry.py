"""Bounded final validation using symmetry-diversified positive searches."""
from pathlib import Path
import hashlib,subprocess,sys,time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200'),str(ROOT/'upper')]
from singletons import stickers,normalize
from convert import move
from model import moves,identity,step,play,frames
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def main(folder):
    lines=(folder/'unresolved.tsv').read_text().splitlines()
    assert len(lines)==1
    k,raw=lines[0].split();s=bytes.fromhex(raw)
    assert hashlib.sha256(s).hexdigest()==k
    proc=subprocess.Popen([str(ROOT/'upper/target/release/target-cpu'),str(ROOT/'data/upper/local-tables'),'2','3000'],
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    assert proc.stdout.readline().strip()=='ready'
    seen=set(); result=None
    try:
        for i,(p,c) in enumerate(ACTIONS):
            t=transform(s,p,c)
            inp,back=normalize(stickers(t))
            if inp in seen:continue
            seen.add(inp)
            tick=time.monotonic()
            proc.stdin.write(inp+'\n');proc.stdin.flush()
            echo,w=proc.stdout.readline().rstrip('\n').split('\t')
            assert echo==inp
            print(i,bool(w),round(time.monotonic()-tick,3),flush=True)
            if w:
                inv=bytes(p.index(j) for j in identity)
                rename=[moves.index(step(inv,step(m,p))) for m in moves]
                reverse={v:i for i,v in enumerate(rename)}
                tw=tuple(move(back[m]) for m in w.split())
                sol=tuple(reverse[m] for m in tw)
                assert len(sol)<=23 and play(s,sol) in frames
                check(s,sol)
                result=''.join(format(m,'x') for m in sol)
                break
            if len(seen)>=16:break
    finally:
        proc.stdin.close()
        assert proc.wait()==0
    with (folder/'retrySym.tsv').open('x') as f:
        if result: print(k,result,sep='\t',file=f)
    print('distinct attempts',len(seen),'solved',bool(result))
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
