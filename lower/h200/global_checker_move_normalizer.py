"""Exhaustive site-conjugation automorphisms of the physical move set.

Enumerates signed face permutations surviving necessary cycle-type tests,
then all equivariant bijections of the five site orbits. Checks the induced
colour relabelings and preservation of the twelve goal frames.
"""
from itertools import permutations,product
from collections import Counter
from pathlib import Path
import json,hashlib
from model import moves,solved,frames,group_actions,step,identity,play,undo


def cycle_type(p):
    seen=set(); lengths=[]
    for i in range(len(p)):
        if i in seen:continue
        j=i;n=0
        while j not in seen:
            seen.add(j);n+=1;j=p[j]
        lengths.append(n)
    return tuple(sorted(lengths))


def orbits():
    todo=set(range(60));out=[]
    while todo:
        q=[min(todo)];seen=set(q)
        for i in q:
            for m in moves:
                j=m[i]
                if j not in seen:seen.add(j);q.append(j)
        todo-=seen;out.append(tuple(sorted(seen)))
    return out


def equivariant_options(orb, f):
    # A map on a transitive orbit is determined by the image of one site.
    root=orb[0];out=[]
    for target in range(60):
        image={root:target};rev={target:root};queue=[root];ok=True
        for i in queue:
            for m in range(16):
                j=moves[m][i];k=moves[f[m%8] ^ (8 if m>=8 else 0)][image[i]]
                if j in image:
                    if image[j]!=k:ok=False;break
                elif k in rev:
                    ok=False;break
                else:
                    image[j]=k;rev[k]=j;queue.append(j)
            if not ok:break
        if ok:
            assert set(image)==set(orb)
            out.append(image)
    return out


def color_maps(p):
    # The values of solved and frames are the visible colour labels.
    maps=[]
    for frame in frames:
        c={}
        for i in range(60):
            a,b=solved[p[i]],frame[i]
            if a in c and c[a]!=b:break
            c[a]=b
        else:
            if len(set(c.values()))!=len(c):continue
            if any(bytes(c[x[p[i]]] for i in range(60)) not in frames for x in frames):continue
            maps.append(tuple(sorted(c.items())))
    return maps


def main():
    typ=[[cycle_type(step(a,b)) for b in moves] for a in moves]
    commute=lambda i,j:step(moves[i],moves[j])==step(moves[j],moves[i])
    faces=[p for p in permutations(range(8))
           if all(commute(i,j)==commute(p[i],p[j]) for i in range(8) for j in range(8))]
    fs=[]
    for p in faces:
        for signs in product((0,8),repeat=8):
            f=tuple(p[i]^signs[i] for i in range(8))
            if all(typ[i][j]==typ[f[i]][f[j]] for i in range(8) for j in range(8)):
                fs.append(f)
    obs=orbits()
    site_perms=set();transforms=set();perms_per_f=Counter()
    for f in fs:
        opts=[equivariant_options(o,f) for o in obs]
        for maps in product(*opts):
            p=bytes(next(d[i] for d in maps if i in d) for i in range(60))
            if len(set(p))!=60:continue
            assert all(step(p,moves[i])==step(moves[f[i]],p) for i in range(8))
            site_perms.add(p);perms_per_f[f]+=1
            for c in color_maps(p):
                transforms.add((p,c))
    known={(p,tuple(sorted((v,c[v]) for v in set(solved)))) for p,c in group_actions()}
    assert known<=transforms,('known missing',len(known-transforms))
    # Independent physical replay of a nontrivial transported word for each
    # visible transformation. Verify conjugation for every generator too.
    from extend23 import check
    word=[0,3,14,6,1,12,8]
    source=play(solved,word)
    for p,colors in sorted(transforms):
        c=dict(colors)
        pi=bytes(p.index(i) for i in identity)
        turn=[moves.index(step(pi,step(m,p))) for m in moves]
        image=lambda x:bytes(c[x[p[i]]] for i in range(60))
        assert all(image(step(source,m))==step(image(source),moves[turn[j]])
                   for j,m in enumerate(moves))
        target=image(source)
        assert play(target,[turn[m] for m in undo(word)])==image(solved)
        check(target,[turn[m] for m in undo(word)],len(word))
    digest=hashlib.sha256(b''.join(p+bytes(v for pair in c for v in pair)
                                  for p,c in sorted(transforms))).hexdigest()
    result=dict(face_commutation_maps=len(faces),signed_pair_cycle_maps=len(fs),
        site_orbit_sizes=list(map(len,obs)),site_conjugators=len(site_perms),
        realised_move_maps=len(perms_per_f),physical_transforms=len(transforms),
        known_transforms=len(known),additional_transforms=len(transforms-known),
        transported_dual_replays=len(transforms),transforms_sha256=digest,
        scope='Site permutations conjugating the 16 moves, combined with visible colour '
              'relabelings preserving the 12 goals. Does not rule out non-site graph automorphisms.')
    print(json.dumps(result,indent=2))
    (Path(__file__).parent/'results/global-checker-move-normalizer.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()
