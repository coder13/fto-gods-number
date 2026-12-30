"""Prepare exact residual shifts as fixed-corner physical finish requests.

Run in data/upper after audit_tails.py 14. The subsequent Rust check rejects
malformed stickers or positions outside the required second-phase domain.
"""
from pathlib import Path
from struct import iter_unpack
from hashlib import sha256
from audit_tails import tails, templates, normalize, B, unpack
from convert import edges, facepairs, initial, move_maps, native, project, rows, apply
from ring_targets import RINGS

TIPS=[n.to_bytes(12,'little') for n in
      (0x130a07110e03170801150c05,0x100b04120f00140902160d06)]+[bytes(B)]
assert sorted(b''.join(TIPS)+RINGS)==list(range(60))


def displaced(s,p,e):
    a=bytearray(s)
    for row in TIPS:
        for i,j in enumerate(p):
            a[row[i]]=s[row[j]]
    for i,j in enumerate(RINGS):
        a[j]=s[RINGS[i//3*3+(i+e//3**(i//3%4))%3]]
    return bytes(a)


def physical(s):
    out=bytearray([255])*72
    for i,v in enumerate(s[:24]):
        out[9*native.index(initial[i])+i//8]=native.index(v)
    for i,(a,b) in enumerate(edges):
        src=facepairs[s[24+i]-24]
        for f in facepairs[i]:
            out[9*f+3+(3-a//2-b//2)]=next(g for g in src if (f.bit_count()-g.bit_count())%2==0)
    for i in range(36,60):
        out[9*native.index(initial[i]-36)+6+i%3]=native.index(s[i]-36)
    assert project(out)==s
    return bytes(v+48 for v in out)


def records(depth=14,native_only=False):
    states=dict(templates())
    bases,_=normalize(states)
    masks={}
    data=Path(f'tails-{depth}-1-11.bin').read_bytes()
    for k,b,_,_,_,mask in iter_unpack('<B12sQQBI',data):
        masks[k,b]=mask
    for k in range(1,12):
        for b,a,w,_ in iter_unpack('<12sQQB',Path(f'key{k}-12.bin').read_bytes()):
            if w>>48!=1:
                continue
            mask=masks.pop((k,b),2**32-1)
            if not mask:
                continue
            x=bytearray(initial[:24]+states[bases[k]][24:])
            for u,v in zip(B,b):
                x[u]=v
            for m in unpack(a):
                x=bytes(move_maps[m](x))
            for j,(p,e) in enumerate(tails):
                if mask>>j&1:
                    target=displaced(x,p,e)
                    if native_only:
                        yield b'-',0,k,b,j,target
                        continue
                    r,= [i for i,perm in enumerate(rows[16:]) if apply(target,perm[:4])==initial[:4]]
                    yield physical(apply(target,rows[16+r])),r,k,b,j,target
    assert not masks


def export(expected=40479,depth=14,native_only=False):
    folder=Path(f'native{depth}' if native_only else f'tail{depth}')
    folder.mkdir(exist_ok=True)
    seen=set()
    digest=sha256()
    with (folder/'targets.txt').open('wb') as f:
        for n,(raw,r,k,b,j,target) in enumerate(records(depth,native_only),1):
            digest.update(target)
            seen.add(raw)
            f.write(raw+f' {r} {k} {b.hex()} {j} {target.hex()}\n'.encode())
    assert n==expected
    if native_only:
        print('native positions',n,'sha256',digest.hexdigest())
    else:
        print('positions',n,'distinct fixed-frame requests',len(seen),'sha256',digest.hexdigest())


def answers(folder=Path('tail14')):
    from convert import move, frames
    # Conjugate physical moves back from the fixed corner to the original frame.
    mapping=[]
    for perm in rows[16:]:
        inv=bytes(perm.index(i) for i in range(60))
        mapping.append(bytes(rows[:16].index(apply(apply(perm,m),inv)) for m in rows[:16]))
    solved={}
    for line in (folder/'recovered.tsv').read_text().splitlines():
        raw,word=line.split('\t')
        w=bytes(move(token) for token in word.split())
        assert len(w)<=22 and raw not in solved
        solved[raw]=w
    for line in (folder/'targets.txt').read_text().splitlines():
        raw,r,k,b,j,target=line.split()
        if raw not in solved:
            continue
        w=bytes(mapping[int(r)][m] for m in solved.pop(raw))
        t=bytes.fromhex(target)
        assert physical(apply(t,rows[16+int(r)]))==raw.encode()
        for m in w:
            t=bytes(move_maps[m](t))
        yield (int(k),bytes.fromhex(b),int(j)),(w,frames.index(t))
    assert not solved


def remaining(folder,next_dir):
    solved={l.split()[0] for l in (folder/'recovered.tsv').read_text().splitlines()}
    missing=[l for l in (folder/'targets.txt').read_text().splitlines() if l.split()[0] not in solved]
    assert len(solved)==len(dict(answers(folder)))
    next_dir.mkdir(exist_ok=True)
    (next_dir/'targets.txt').write_text(''.join(l+'\n' for l in missing))
    print('input',len(missing)+len(solved),'native replay',len(solved),'remaining',len(missing))


if __name__=='__main__':
    from argparse import ArgumentParser
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--expected',type=int,default=40479)
    parser.add_argument('--depth',type=int,choices=(12,13,14),default=14)
    parser.add_argument('--native-only',action='store_true')
    parser.add_argument('folders',type=Path,nargs='*')
    args=parser.parse_args()
    if not args.folders:
        export(args.expected,args.depth,args.native_only)
    elif len(args.folders)==2:
        remaining(*args.folders)
    else:
        parser.error('expected an input and an output directory')
