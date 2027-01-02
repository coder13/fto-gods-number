"""Low-overhead reader for merged target-23 shards.

Fresh merged shards and local positive-only ledger collection use this
path. Independent audits and restarts still call run.check_receipt.
"""
import json
from operator import itemgetter
from time import monotonic

from model import frames,identity,moves,require
from run import (DIGITS,bounds,encode,hit,preceding,prefix_count,receipt,sha,
                 take,write)

# Independently apply moves in forward order after run.hit has checked
# the word, its shard and its inverse. Every triple is a permutation of
# the same 60 indices. Building 4096 entries once avoids a third of the
# Python calls needed for pairs, without a 65536-entry four-turn table.
_SINGLE=tuple(itemgetter(*p) for p in moves)
_DOUBLE=tuple(tuple(itemgetter(*(p[j] for j in q)) for q in moves) for p in moves)
_TRIPLE=tuple(tuple(tuple(itemgetter(*turn(pair(identity))) for turn in _SINGLE)
                    for pair in pairs) for pairs in _DOUBLE)
_DIGITS=bytes.maketrans(DIGITS.encode('ascii'),bytes(range(16)))


def forward(state,word):
    n=len(word)
    for k in range(0,n-2,3):
        state=_TRIPLE[word[k]][word[k+1]][word[k+2]](state)
    if n%3==2:
        state=_DOUBLE[word[-2]][word[-1]](state)
    elif n%3==1:
        state=_SINGLE[word[-1]](state)
    return bytes(state)


def check_word(p,i,key,f,raw,root):
    require(type(f) is int and isinstance(raw,str),'invalid hit encoding')
    require(hit(p,i,f,raw,root,fast=True)==key,'inverse mismatch')
    # run.hit already called parse and rejected non-hex or empty words.
    word=b'' if raw=='-' else raw.encode('ascii').translate(_DIGITS)
    require(forward(bytes.fromhex(key)+root[24:],word)==frames[f],
            'forward mismatch')


def check_levels(p,a,b,levels):
    require(len(levels)==p['depth']-p['split'],'bad level count')
    for j,x in enumerate(levels):
        require(type(x) is int and x>=0,'bad level count')
        if j==0 or p['split']+j < p['depth']-p['radius']:
            require(x==preceding(p,b,j)-preceding(p,a,j),'incomplete unfiltered level')
        else:
            require(x<=16*levels[j-1],'bad filtered count')


def positive_hits(p,i,rec,root):
    """Fast replay only for positive data that will undergo ledger.verify.

    Match run.check_receipt's structure and counts. Check every hit both
    ways. No result from this function retires a shard or proves a miss.
    The caller must use run.read to verify canonical encoding and checksum.
    """
    require(p['depth'] in (22,23) and p['split']==4 and p['orbit'] and not p['pair']
            and 0<=i<p['shards']==prefix_count(p),'incompatible positive receipt')
    require(set(rec)=={'plan','shard','begin','count','expanded','hits'}
            and type(rec['shard']) is int and rec['shard']==i
            and rec['plan']==sha(encode(p)),'wrong receipt')
    a,b,n=bounds(p,i)
    require(rec['begin']==[a,b,n],'wrong range')
    check_levels(p,a,b,rec['expanded'])
    hits,total=rec['hits'],rec['count']
    require(isinstance(hits,dict) and type(total) is int and total>=len(hits)
            and bool(total)==bool(hits),'hit count')
    for key,(f,raw) in hits.items():
        check_word(p,i,key,f,raw,root)
    return hits


def execute_target(proc,args,p,root,i,start):
    require(args.merge and not args.replay and p['depth']==23 and p['radius']==11
            and p['orbit'] and not p['pair'] and p['split']==4
            and 0<=i<p['shards']==prefix_count(p),'unsupported target stream')
    print(i,file=proc.stdin,flush=True)
    idx,*begin=map(int,take(proc.stdout,'begin'))
    a,b,n=bounds(p,i)
    require(idx==i and begin==[a,b,n],'wrong opening')
    hits={}
    total=0
    while True:
        line=proc.stdout.readline()
        require(line.endswith('\n'),'truncated target stream')
        fields=line.split()
        if fields and fields[0]=='done':
            shard,count,*levels=map(int,fields[1:])
            require(shard==i and count==total,'bad target footer')
            break
        tag,f,raw,multiplicity,key=fields
        f=int(f)
        multiplicity=int(multiplicity)
        require(tag=='merged' and multiplicity>0 and key not in hits,'bad merged row')
        check_word(p,i,key,f,raw,root)
        hits[key]=[f,raw]
        total+=multiplicity
    # Check the full unfiltered prefix and all filtered expansion bounds
    # before writing any bytes. Counts are never an exclusion certificate.
    check_levels(p,a,b,levels)
    rec=dict(plan=sha(encode(p)),shard=i,begin=begin,count=total,expanded=levels,hits=hits)
    write(receipt(args.dir,i),rec)
    print(json.dumps(dict(shard=i,hits=total,corners=len(hits),
                          expanded=levels,elapsed=monotonic()-start)),flush=True)
    return rec
