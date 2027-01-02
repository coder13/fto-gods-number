"""Verify positive coverage of body receipts, including symmetry lifts.

Each reported covered corner has an explicit solution replayed on 72
stickers. This does not verify GPU omissions or certify any exclusion.
"""
import argparse
from functools import lru_cache
from operator import itemgetter
from pathlib import Path
from model import (identity, moves, play, require, solved, stabilizer, step,
                   corner_tree, frames)
from positive import convert, stickers32
from run import check_receipt, read, receipt, parse, validate


# Native pullbacks compose right-to-left. Translate the site indices,
# then index the original state once. The 72-sticker check below uses
# independently generated geometry and forward itemgetter permutations.
_NATIVE=tuple(m+bytes(196) for m in moves)
_PAD=bytes(196)


def native_end(state,word):
    require(len(state)==60,'bad native state length')
    indices=identity
    for m in reversed(word):
        indices=indices.translate(_NATIVE[m])
    return indices.translate(state+_PAD)


@lru_cache(None)
def physical_maps():
    geo={convert.move(name):tuple(p) for name,p in stickers32.moves().items()}
    require(set(geo)==set(range(16)),'geometric move census')
    return tuple(itemgetter(*geo[i]) for i in range(16))


def physical_play(state,word,geo):
    for m in word:
        state=geo[m](state)
    return bytes(state)


@lru_cache(None)
def corners():
    # All face turns, with no requirement to return the edges and centres.
    queue = [solved[:24]]
    seen = set(queue)
    turns=[itemgetter(*m[:24]) for m in moves]
    for x in queue:
        for turn in turns:
            y = bytes(turn(x))
            if y not in seen:
                seen.add(y)
                queue.append(y)
    require(len(seen)==11520 and seen==set(corner_tree()),'corner projection mismatch')
    return frozenset(seen)


def extra_words(source,body):
    yield from extra_rows(source.read_text().splitlines(),body)


def extra_rows(lines,body):
    # Convert solver words into the exact same orientation as the job.
    turns=stickers32.moves()
    index={bytes(p):convert.move(m) for m,p in turns.items()}
    goals={step(stickers32.SOLVED,p) for p in stickers32.frames()}
    for line in lines:
        raw,text=line.split('\t')
        start=bytes(map(int,raw))
        require(len(start)==72 and max(start)<8,'bad stickers')
        y=start
        for name in text.split():
            y=step(y,turns[name])
        require(y in goals and len(text.split())<=23,'extra solution failed')
        matched=False
        for r in stickers32.frames():
            x=convert.project(step(start,r))
            if x[24:]!=body:
                continue
            inv=bytes(r.index(i) for i in range(72))
            w=[index[step(inv,step(turns[m],r))] for m in text.split()]
            require(play(x,w)==convert.project(step(y,r)),'rotation mismatch')
            matched=True
            yield x[:24].hex(),w
        require(matched,'unrelated solution')


def audit(folder, mode, output, extra=(), seed=None, also=()):
    plan=read(folder/'plan.json')
    base=plan['base']
    require(__debug__ and plan['depth']<=23 and plan['orbit'],'wrong plan')
    root=play(solved,parse(base))
    expected=range(plan['shards'])
    if mode in ('canonical','tight'):
        from prefix23 import checked
        from run import prefix_count
        validate(plan)
        require(plan['split']==4 and plan['shards']==prefix_count(plan),
                'canonical plan')
        if plan['pair']:
            expected=checked(base,4)
        else:
            from check_openings import reduced
            from orbit_prefix import openings
            tight=reduced(base)[0]
            expected=tight if mode=='tight' else openings(base)
    done=0
    direct={}
    for i in expected:
        path=receipt(folder,i)
        if mode=='partial' and not path.exists():
            continue
        rec=read(path)
        for c,(f,raw) in check_receipt(plan,i,rec,root).items():
            w=parse(raw)
            if c not in direct or len(w)<len(direct[c]):
                direct[c]=w
        done+=1
    if seed and (seed/folder.name).is_dir():
        from pilot_rows import load_rows
        require(mode=='partial','pilots can only supplement positive audits')
        _,prior=load_rows(seed/folder.name,base,plan['depth'])
        for c,w in prior.items():
            if c not in direct or len(w)<len(direct[c]):
                direct[c]=w
    require(done>0 or direct,'no receipts')
    if also:
        # Join verified direct words before lifting shared corner orbits.
        # No counts or negative evidence transfer between searches.
        from pilot_rows import load_rows
        require(mode=='partial','additional folders require positive-only mode')
        for other in also:
            other_plan=read(other/'plan.json')
            _,more=load_rows(other,base,other_plan['depth'])
            for c,w in more.items():
                if c not in direct or len(w)<len(direct[c]):
                    direct[c]=w
    for source in extra:
        for c,w in extra_words(source,root[24:]):
            if c not in direct or len(w)<len(direct[c]):
                direct[c]=w
    universe=corners()
    actions=[]
    for p,c in stabilizer(base)[0]:
        inv=bytes(p.index(i) for i in identity)
        turns=[moves.index(step(inv,step(m,p))) for m in moves]
        actions.append((p,c,turns))
    geo=physical_maps()
    goals={convert.project(y):y for r in stickers32.frames()
           for y in [step(stickers32.SOLVED,r)]}
    require(set(goals)==set(frames),'physical frames')
    proofs={}
    for key,w in sorted(direct.items(),key=lambda it:len(it[1])):
        x=bytes.fromhex(key)+root[24:]
        if x[:24] in proofs:
            continue
        for p,c,t in actions:
            y=step(c,step(x,p))
            require(y[24:]==root[24:] and y[:24] in universe,'lifted row')
            if y[:24] in proofs:
                continue
            word=[t[m] for m in w]
            end=native_end(y,word)
            require(end in goals,'lifted word failed')
            start=physical_play(goals[end],(m^8 for m in reversed(word)),geo)
            require(convert.project(start)==y,'geometric inverse mismatch')
            require(physical_play(start,word,geo)==goals[end],'geometric replay failed')
            proofs[y[:24]]=(start,word)
    if output:
        names={convert.move(m):m for m in stickers32.moves()}
        digits=bytes.maketrans(bytes(range(8)),b'01234567')
        with output.open('x') as f:
            for k,(raw,w) in sorted(proofs.items()):
                print(k.hex(),raw.translate(digits).decode('ascii'),' '.join(names[m] for m in w),sep='\t',file=f)
    missing=sorted(universe-proofs.keys())
    print('positive audit only',done,'of',len(expected),'shards',len(direct),
          'direct rows',len(proofs),'physical solutions',len(missing),'unresolved')
    for k in missing[:20]:
        print(k.hex())


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--mode',choices=['partial','all','canonical','tight'],required=True)
    ap.add_argument('--output',type=Path)
    ap.add_argument('--seed',type=Path,help='positive-only depth-22 and depth-23 pilots')
    ap.add_argument('--extra',type=Path,action='append',default=[],
                    help='additional physical solutions through 23 for positive coverage only')
    ap.add_argument('--also',type=Path,action='append',default=[],
                    help='additional target receipt folders for positive replay only')
    a=ap.parse_args()
    audit(a.folder,a.mode,a.output,a.extra,a.seed,a.also)
