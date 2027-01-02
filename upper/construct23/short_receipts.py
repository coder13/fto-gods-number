"""Shorten global individual receipts and propagate their spare turn."""
from collections import Counter
import gzip
from operator import itemgetter
from pathlib import Path
import sys
from shorten import ROOT, rules, reduce_word
sys.path.insert(0,str(ROOT/'lower/h200'))
from model import moves, identity, play, frames
from run import parse
from neighbor_seeds import simplify_neighbor

def receipts():
    folder=ROOT/'lower/h200/results'
    with gzip.open(folder/'global-frontier-returns.tsv.gz','rt') as f:
        for line in f:
            raw,w=line.split()
            yield bytes.fromhex(raw),tuple(int(m,16) for m in w) if w!='-' else ()
    for name in ('global-gaps-answers.tsv','global-gaps-derived.tsv',
                 'global-return-nine.tsv','global-return-extra.tsv'):
        for line in (folder/name).open():
            raw,w=line.split()
            yield bytes.fromhex(raw),tuple(parse(w))

def main():
    table=rules()
    lengths=Counter()
    added=set()
    for s,w in receipts():
        assert len(s)==60 and len(w)<=23 and play(s,w) in frames
        v=reduce_word(w,table)
        assert play(s,v) in frames
        lengths[len(w),len(v)]+=1
        if len(w)>22 and len(v)<=22:
            for m in range(16):
                x=play(s,(m,))
                sol=(m^8,)+v
                assert len(sol)<=23 and play(x,sol) in frames
                added.add(x)
    print('lengths',sorted(lengths.items()))
    print('distinct newly offered oriented neighbors',len(added))
    print('Scope: four individual files and frontier receipts; overlap with global coverage untested.')
    return added

if __name__=='__main__': main()
