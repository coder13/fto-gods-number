"""Separate return-path keys from the previous census. Run in data/upper."""
from collections import Counter
from pathlib import Path
from struct import Struct, iter_unpack
from hashlib import sha256

RECORD=Struct('<12sQQB')
OUT=Path('returns7')


def read(name):
    return {b:(a,w,f) for b,a,w,f in RECORD.iter_unpack(Path(name).read_bytes())}


def main():
    OUT.mkdir(exist_ok=True)
    if not (OUT/'native-key.bin').exists():
        (OUT/'native-key.bin').symlink_to('../native-key.bin')
    new=[None]
    totals=Counter()
    digest=sha256()
    for k in range(1,12):
        old=read(f'key{k}-12.bin')
        short=read(f'ret7-key{k}-11.bin')
        longer=read(f'ret7-key{k}-12.bin')
        assert sorted(short)==[b for b,(_,w,_) in longer.items() if w<1<<48]
        new.append({b:v for b,v in longer.items() if b not in old})
        data=b''.join(RECORD.pack(b,*v) for b,v in new[k].items())
        (OUT/f'key{k}-12.bin').write_bytes(data)
        digest.update(data)
        counts=Counter((w.bit_length()-1)//4 for _,w,_ in new[k].values())
        totals.update(counts)
        print('ring',k,'short',len(new[k])-counts[12],'twelve',counts[12])
    both=Counter()
    for k,b,a,w,f,m in iter_unpack('<B12sQQBI',Path('new13-1-11.bin').read_bytes()):
        if m==2489 and b in new[k]:
            both[(new[k][b][1].bit_length()-1)//4]+=1
    print('new',sum(totals.values()),'lengths',sorted(totals.items()))
    print('also among thirteen',sum(both.values()),'lengths',sorted(both.items()))
    print('concatenated sha256',digest.hexdigest())


if __name__=='__main__':
    main()
