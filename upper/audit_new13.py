"""Check native 13-only witnesses independently of the C++ shift tables."""
from array import array
from collections import Counter
from pathlib import Path
from struct import iter_unpack

from audit_tails import coordinate, add, neg, shell, templates, normalize, initial, B
from convert import move_maps, frames
from key_pages import unpack
from orbit13 import prod, inverse

# A missing coordinate u of the first anchor remains open exactly when
# delta*u is also missing. Store the inverse images by their relative shift.
gap={c: [e for e in range(81) if not (s>>(729+e))&1] for c,s in shell.items()}
gap={c:g for c,g in gap.items() if g}
indices={p:81*i for i,p in enumerate(shell)}
offsets=[(c,e) for c in gap for e in gap[c]]
assert len(offsets)==2489 and len(gap)==1260


def overlap():
    table=[array('H') for _ in range(933120)]
    i=0
    for u,es in gap.items():
        inv=inverse(u)
        for v,fs in gap.items():
            row=indices[prod(v,inv)]
            for j,e in enumerate(es):
                for f in fs:
                    table[row+add[f][neg[e]]].append(i+j)
        i+=len(es)
    assert sum(map(len,table))==2489**2 and sum(not x for x in table)==63732
    return table


def main(expected_prior=1183784):
    db=overlap()
    st=dict(templates())
    bases,_=normalize(st)
    previous=[set() for _ in range(12)]
    for k in range(1,12):
        for b,*_ in iter_unpack('<12sQQB',Path(f'key{k}-12.bin').read_bytes()):
            previous[k].add(b)
    assert sum(map(len,previous))==expected_prior
    refs={}
    completed=Counter()
    n=0
    for k,b,a,w,f,m in iter_unpack('<B12sQQBI',Path('new13-1-11.bin').read_bytes()):
        assert b not in previous[k] and len(unpack(w))==13
        x=bytearray(initial[:24]+st[bases[k]][24:])
        for j,t in zip(B,b):
            x[j]=t
        for move in unpack(a)+unpack(w):
            x=bytes(move_maps[move](x))
        assert x==frames[f]
        n+=1
        if (k,b) not in refs:
            assert m==2489
            refs[k,b]=(a,None,1)
            continue
        ref,old,count=refs[k,b]
        p,e=coordinate(ref)
        q,z=coordinate(a)
        d,h=prod(inverse(q),p),add[e][neg[z]]
        if old is None:
            rem=db[indices[d]+h]
        else:
            rem=[i for i in old if add[h][offsets[i][1]] in gap.get(prod(d,offsets[i][0]),())]
        assert m==len(rem) and m<(2489 if old is None else len(old))
        if not m:
            completed[count+1]+=1
        refs[k,b]=(ref,rem,count+1)
    single=sum(x is None for _,x,_ in refs.values())
    left=sum(2489 if x is None else len(x) for _,x,_ in refs.values())
    expected=[len(refs),n,single,sum(completed.values()),completed[2],completed[3],left]
    assert expected==list(map(int,Path('new13.log').read_text().splitlines()[-1].split()[1::2]))
    print('new',len(refs),'replayed',n,'only one',single,'full',sum(completed.values()),
          'full by witness count',sorted(completed.items()),'missing',left)


if __name__=='__main__':
    from argparse import ArgumentParser
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--prior',type=int,default=1183784)
    main(parser.parse_args().prior)
