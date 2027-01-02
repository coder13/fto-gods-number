"""Propagate verified <=23 words to adjacent body families.

A source solution of length <=22 solves each one-turn neighbour in <=23.
A length-23 word also suffices when its first face is the neighbour's
face, because two consecutive turns of one face combine or cancel.
Optionally commute the incoming turn through the first move to combine
with the second move as well.
Native symmetries transport the solutions to a common body representative.
This produces planning counts only and never modifies a ledger.
"""
import argparse
from collections import Counter
from functools import lru_cache
import gzip
from operator import itemgetter
from pathlib import Path
import random

from coverage_probe import selected_bodies
from model import (corner_tree,frames,group_actions,identity,moves,play,solved,step)
from run import parse

HERE=Path(__file__).resolve().parent
TAIL=bytes(range(60,256))
ACTIONS=group_actions()
BODY_GET=[itemgetter(*p[24:]) for p,c in ACTIONS]
TRANSLATE=[c+TAIL for p,c in ACTIONS]
COMMUTES=[[step(a,b)==step(b,a) for b in moves] for a in moves]
PREFIX_MASK=[[sum(1<<f for f in range(8) if
                    f==a%8 or (f==b%8 and COMMUTES[f^8][a]))
              for b in range(16)] for a in range(16)]


def eligible(w,commuting):
    if len(w)<=22: return 256
    if commuting and len(w)>=2: return PREFIX_MASK[w[0]][w[1]]
    return 1<<(w[0]%8)


def transform_body(body,g):
    return bytes(BODY_GET[g](solved[:24]+body)).translate(TRANSLATE[g])


@lru_cache(maxsize=50000)
def canonical(body):
    state=solved[:24]+body
    return min((bytes(get(state)).translate(t),g)
               for g,(get,t) in enumerate(zip(BODY_GET,TRANSLATE)))


def simplify_neighbor(m,w,commuting=False):
    back=m^8
    if len(w)<=22:
        return [back,*w]
    if len(w)==23 and w[0]%8==m%8:
        return list(w[1:]) if w[0]==m else [m,*w[1:]]
    if (commuting and len(w)==23 and w[1]%8==m%8
            and COMMUTES[back][w[0]]):
        return ([w[0],*w[2:]] if w[1]==m
                else [w[0],m,*w[2:]])
    return None


def run(limit,seed,close_symmetry=False,commuting=False,full_bodies=None,ranked_bodies=None):
    corners=sorted(corner_tree())
    index={c:i for i,c in enumerate(corners)}
    move_maps=[[index[bytes(get(c))] for c in corners]
               for get in (itemgetter(*m[:24]) for m in moves)]
    sym_maps={}
    renames={}
    def move_rename(g):
        if g not in renames:
            p,c=ACTIONS[g]
            inv=bytes(p.index(i) for i in identity)
            renames[g]=[moves.index(step(inv,step(m,p))) for m in moves]
        return renames[g]
    def corner_map(g):
        if g not in sym_maps:
            p,c=ACTIONS[g]
            get=itemgetter(*p[:24]); tr=c+TAIL
            sym_maps[g]=[index[bytes(get(x)).translate(tr)] for x in corners]
        return sym_maps[g]
    _,bodies=selected_bodies()
    known={canonical(b)[0] for b in bodies}
    folder=HERE/'results/runpod-a40/target-ledgers'
    files=sorted(folder.glob('*.txt.gz'))
    rng=random.Random(seed)
    chosen=rng.sample(files,min(limit,len(files)))
    covered={}
    origins={}
    checks=0
    for path in chosen:
        with gzip.open(path,'rt') as f:
            tag,body=f.readline().split()
            body=bytes.fromhex(body)
            lines=f.read().splitlines()
        if tag!='FTO1' or len(lines)!=len(corners) or body not in bodies:
            raise ValueError('invalid source ledger')
        words=[parse(s) for s in lines]
        if any(len(w)>23 for w in words):
            raise ValueError('overlong source')
        status=[eligible(w,commuting) for w in words]
        if close_symmetry:
            for h in range(len(ACTIONS)):
                if transform_body(body,h)!=body: continue
                sm=corner_map(h); rm=move_rename(h)
                for j,w in enumerate(words):
                    if len(w)<=22:
                        mask=256
                    elif commuting and len(w)>=2:
                        mask=PREFIX_MASK[rm[w[0]]][rm[w[1]]]
                    else:
                        mask=1<<(rm[w[0]]%8)
                    status[sm[j]] |= mask
        for m in range(16):
            newbody=step(solved[:24]+body,moves[m])[24:]
            key,g=canonical(newbody)
            if key in known: continue
            origins.setdefault(key,(int(path.name.split('.')[0]),m))
            target=covered.setdefault(key,bytearray(len(corners)))
            sm=corner_map(g); mm=move_maps[m]
            p,c=ACTIONS[g]
            pinv=bytes(p.index(i) for i in identity)
            rename=None
            for j,w in enumerate(words):
                if not status[j] & (256 | (1<<(m%8))):
                    continue
                k=sm[mm[j]]
                target[k]=1
                # Check a few transported words against the actual state.
                if checks<64 and j%211==0 and eligible(w,commuting) & (256 | (1<<(m%8))):
                    if rename is None:
                        rename=[moves.index(step(pinv,step(x,p))) for x in moves]
                    v=simplify_neighbor(m,w,commuting)
                    if v is None: continue  # Coverage may come from a stabilizer image.
                    x=step(c,step(step(corners[j]+body,moves[m]),p))
                    y=play(x,[rename[z] for z in v])
                    if y not in frames or x[:24]!=corners[k] or x[24:]!=key:
                        raise ValueError('transport mismatch')
                    checks+=1
    if close_symmetry:
        for body,mask in covered.items():
            for g in range(len(ACTIONS)):
                if transform_body(body,g)!=body: continue
                sm=corner_map(g)
                for j in range(len(corners)):
                    if mask[j]: mask[sm[j]]=1
    hist=Counter(sum(mask) for mask in covered.values())
    total=len(covered)*len(corners)
    if full_bodies is not None:
        with full_bodies.open('x') as f:
            for body,mask in sorted(covered.items()):
                if sum(mask)==len(corners):
                    source,move=origins[body]
                    f.write(f'{body.hex()}\t{source}\t{move}\n')
    if ranked_bodies is not None:
        with ranked_bodies.open('x') as f:
            for body,mask in sorted(covered.items(),key=lambda x:(-sum(x[1]),x[0]))[:32]:
                source,move=origins[body]
                missing=','.join(str(i) for i,v in enumerate(mask) if not v) or '-'
                f.write(f'{body.hex()}\t{source}\t{move}\t{sum(mask)}\t{missing}\n')
    return dict(source_families=len(chosen),new_canonical_bodies=len(covered),
                possible_rows=total,seeded_rows=sum(n*v for n,v in hist.items()),
                fully_seeded_bodies=hist[len(corners)],transport_checks=checks,
                coverage_histogram=dict(sorted(hist.items())))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--limit',type=int,default=64)
    p.add_argument('--seed',type=int,default=41)
    p.add_argument('--close-symmetry',action='store_true')
    p.add_argument('--commuting-prefix',action='store_true')
    p.add_argument('--output',type=Path)
    p.add_argument('--full-bodies',type=Path)
    p.add_argument('--ranked-bodies',type=Path)
    a=p.parse_args()
    if a.limit<1: p.error('positive limit required')
    import json
    result=run(a.limit,a.seed,a.close_symmetry,a.commuting_prefix,a.full_bodies,a.ranked_bodies)
    result['close_symmetry']=a.close_symmetry
    result['commuting_prefix']=a.commuting_prefix
    result['seed']=a.seed
    if a.output:
        with a.output.open('x') as f: json.dump(result,f,indent=2);f.write('\n')
    print({k:v for k,v in result.items() if k!='coverage_histogram'})


if __name__=='__main__':
    main()
