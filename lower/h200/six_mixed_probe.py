"""One-thread test of mixed centers against an archived depth-16 control.

Run python3 -B lower/h200/six_mixed_probe.py. The search takes one left
edge bucket from the archived split, with no move information in the
native input. Only the temporary test model and binary are generated.
"""
from array import array
import gzip
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from six_mixed import action,inv,opportunities
from model import (group_actions,identity,step,solved,rotations,play,undo,require,frames)
from six_lifts import pose
from six_sample import lifted
from twist_ball import key
from twist_packed import model
from inverse_six_test import conjugate
from order_six import audit,fmt
from run import parse

HERE=Path(__file__).resolve().parent

def unpack(v):
    require(0<=v<12<<32,'encoded path')
    return rotations[v>>32],[(v>>(4*j))&15 for j in reversed(range(8))]

def rename(p,w):
    return [conjugate(p)[m] for m in w]

def main():
    with gzip.open(HERE/'six_fixed.tsv.gz','rt') as f:
        record,=[s for s in f if s.startswith('6287\t')]
    i,x,text=record.split()
    i=int(i)
    t=bytes.fromhex(x)
    require(opportunities(t)>1 and len(parse(text))==16,'mixed control')
    rows=lifted({i:t})
    e=key(play(solved,parse(text)[:8]))[24:36]
    # Bind both replays to the exact archival case and state bytes.
    q=[None]*i+[t]
    audit(q,[record])
    with TemporaryDirectory(dir=HERE,prefix='six_mixed_') as name:
        tmp=Path(name)
        exe=tmp/'probe'
        subprocess.run(['c++','-O3','-std=c++17','-march=native','-pthread',HERE/'six_mixed_probe.cpp','-o',exe],check=True)
        edges,cs=model(tmp)
        idx={v:j for j,v in enumerate(cs)}
        with (tmp/'model').open('ab') as f:
            f.write(b''.join(rotations))
            f.write(b''.join(action(p,c) for p,c in group_actions()))
            array('I',[[x for x,_ in edges].index(e)]).tofile(f)
            for _,batch in rows:
                u=batch[i];f.write(u)
                h=pose(u[:24])
                array('H',(idx[b''.join(h[x[j:j+4]] for j in range(0,24,4))] for x in cs)).tofile(f)
        subprocess.run([exe],cwd=tmp,check=True)
        hits=(tmp/'mixed-hits').read_text().splitlines()
    require(hits,'missing planted intersection')
    for line in hits:
        j,g,u,v=map(int,line.split())
        p,c=group_actions()[g]
        a,batch=rows[j]
        r,w=unpack(u)
        s,z=unpack(v)
        require(step(c,step(play(step(batch[i],r),w),p))==play(step(solved,s),z),'middle')
        word=rename(inv(r),w+rename(inv(p),undo(z)))
        require(play(batch[i],word) in frames,'target lift')
        word=rename(inv(a),word)
        audit(q,[f'{i}\t{x}\t{fmt(word)}'])
        print('verified mixed control',i,fmt(word),'variant',j,'multiplicity',opportunities(t))

if __name__=='__main__':main()
