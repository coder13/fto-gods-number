"""Audit the extra eight-move return solutions, relative to both older lists."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from struct import iter_unpack

from convert import move_maps, frames, initial
from join_data import B
from key_pages import unpack
from return_keys import RECORD, read
from ring_targets import templates, normalize


def main():
    states=dict(templates())
    bases,_=normalize(states)
    new=[set() for _ in range(12)]
    lengths=Counter()
    digest=sha256()
    for k in range(1,12):
        prior=read(f'seven/key{k}-12.bin')
        added=read(f'ret8-key{k}-12.bin')
        assert read(f'ret7-key{k}-12.bin').keys()<=added.keys()
        for b in sorted(added.keys()-prior.keys()):
            a,w,f=added[b]
            assert len(unpack(w))<=12
            s=bytearray(initial[:24]+states[bases[k]][24:])
            for j,v in zip(B,b):
                s[j]=v
            for m in unpack(a)+unpack(w):
                s=bytes(move_maps[m](s))
            assert s==frames[f]
            new[k].add(b)
            lengths[len(unpack(w))]+=1
            digest.update(bytes([k])+RECORD.pack(b,a,w,f))
        print('ring',k,'new',len(new[k]))
    print('new through twelve',sum(lengths.values()),'by depth',sorted(lengths.items()))
    print('sha256',digest.hexdigest())
    found=Counter()
    for k,b,_,_,_,m in iter_unpack('<B12sQQBI',Path('seven/new13-1-11.bin').read_bytes()):
        if b in new[k]:
            if m==2489:
                found['prior thirteen']+=1
            if m==0:
                found['prior thirteen full']+=1
    print('also in prior thirteen',found['prior thirteen'],'including full',found['prior thirteen full'])
    print('new outside both',sum(lengths.values())-found['prior thirteen'])


if __name__=='__main__':
    main()
