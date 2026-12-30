"""Replay alternate native anchors and check their 32-bit masks against Lean rows."""
from functools import lru_cache
from operator import itemgetter
from pathlib import Path
import re
from struct import iter_unpack
from check_words import SRC
from convert import initial, move_maps, frames, rows
from key_pages import A, B, unpack, normalize, templates


def read_shells():
    text=(SRC/'ShellData.lean').read_text().split('def mask')[0]
    chunks=re.findall(r'0x[0-9a-f]+',text)
    assert len(chunks)==720
    shell={}
    order=[]
    for raw in chunks:
        n=int(raw,16)
        for _ in range(16):
            r=n%(1<<1051)
            n>>=1051
            p=bytes((r>>(4*j))&15 for j in range(12))
            assert sorted(p)==list(range(12)) and p not in shell
            order.append(p)
            shell[p]=r>>160
    assert len(order)==11520 and order[0]==bytes(range(12))
    return shell,order[-1]


shell,flip=read_shells()
turns={m:itemgetter(*(B.index(rows[m][i]) for i in B)) for m in A}
tails=[(p,e) for p in shell for e in range(81) if not (shell[p]>>(810+e))&1]
assert len(tails)==32 and [p for p,_ in tails]==[bytes(range(12))]*6+[flip]*26


def plus(a,b):
    return sum(((a//i+b//i)%3)*i for i in [1,3,9,27])


add=[[plus(a,b) for b in range(81)] for a in range(81)]
neg=[x.index(0) for x in add]


@lru_cache(130000)
def coordinate(a):
    c=bytes(range(12))
    e=0
    for m in unpack(a):
        c=bytes(turns[m](c))
        t=A.index(m)
        e=add[e][3**(t%4)*(1+t//4)]
    return c,e


@lru_cache(150000)
def leftover(c,e,length):
    return sum(1<<i for i,(p,f) in enumerate(tails)
               if not (shell[bytes(c[j] for j in p)]>>(81*(22-length)+add[e][f]))&1)


def audit(top,expected=576206):
    states=dict(templates())
    bases,_=normalize(states)
    remaining={}
    for k in range(1,12):
        for b,a,w,f in iter_unpack('<12sQQB',Path(f'key{k}-12.bin').read_bytes()):
            if w>>48==1:
                remaining[k,b]=(a,2**32-1)
    assert len(remaining)==expected
    improvements=0
    solved_by_one=0
    data=Path(f'tails-{top}-1-11.bin').read_bytes()
    for k,b,a,w,f,mask in iter_unpack('<B12sQQBI',data):
        ref,old=remaining[k,b]
        s=bytearray(initial[:24]+states[bases[k]][24:])
        for j,v in zip(B,b):
            s[j]=v
        word=unpack(w)
        assert 12<=len(word)<=top
        for m in unpack(a)+word:
            s=bytes(move_maps[m](s))
        assert s==frames[f]
        p,e=coordinate(ref)
        q,z=coordinate(a)
        c=bytes(q.index(x) for x in p)
        rest=leftover(c,add[e][neg[z]],len(word))
        assert mask==old&rest and mask!=old
        solved_by_one+=rest==0
        remaining[k,b]=(ref,mask)
        improvements+=1
    full=sum(m==0 for _,m in remaining.values())
    missed=sum(m.bit_count() for _,m in remaining.values())
    print('top',top,'updates',improvements,'keys',len(remaining),'full',full,
          'last witness alone sufficient',solved_by_one,'missing',missed,flush=True)
    totals=Path(f'tails{top}.log').read_text().splitlines()[-1].replace('tail pairs','pairs').split()
    assert list(map(int,totals[1::2]))==[improvements,expected,full,32*expected,missed]


if __name__=='__main__':
    from argparse import ArgumentParser
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--expected',type=int,default=576206)
    parser.add_argument('depths',nargs='+',type=int)
    args=parser.parse_args()
    for depth in args.depths:
        audit(depth,args.expected)
