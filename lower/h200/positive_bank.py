"""Rebuild the optional through-23 witness bank from the handoff rank/ directory.

Neither an absent row nor any CPU search metadata counts as an exclusion.
"""
import argparse
from collections import defaultdict
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from audit_rows import extra_words
from model import play,require,solved,frames
from run import parse

HERE=Path(__file__).resolve().parent
BANK=HERE/'results/pilot24/positive23.tsv.gz'


def build(rank):
    starts={}
    for name,offset in [('starts',0),('starts12',1345)]:
        for line in (rank/name).read_text().splitlines():
            raw,i,key=line.split()
            require(raw not in starts,'duplicate start')
            starts[raw]=(int(i)+offset,key)
    best={}
    for name in ('shorter.tsv','solved25.tsv','words12.tsv'):
        for line in (rank/name).read_text().splitlines():
            raw,word=line.split('\t')
            length=len(word.split())
            require(raw in starts and 0<length<=25,'invalid start or word')
            if length<=23:
                best[raw]=min(best.get(raw,(24,'')),(length,word))
    grouped=defaultdict(list)
    for raw,(_,word) in sorted(best.items()):
        grouped[starts[raw][0]].append(raw+'\t'+word+'\n')
    with gzip.open(HERE/'results/pilot24/catalogue.gz','rt') as f:
        bases={i:r.split()[2] for i,r in enumerate(f,31)}
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'words.tsv'
        for i,lines in sorted(grouped.items()):
            path.write_text(''.join(lines))
            body=play(solved,parse(bases[i]))[24:]
            found=set()
            for key,w in extra_words(path,body):
                require(play(bytes.fromhex(key)+body,w) in frames,'native replay')
                found.add(key)
            require(all(starts[s.split()[0]][1] in found for s in lines),'orientation')
    return ''.join(f'{i}\t{s}' for i in sorted(grouped) for s in grouped[i]).encode()


def select(jobs,path=BANK):
    grouped=defaultdict(list)
    with gzip.open(path,'rb') as f:
        for line in f:
            key,row=line.split(b'\t',1)
            i=int(key)
            if i in jobs:
                grouped[i].append(row)
    return {f'data/pilot/axis{i}.tsv':b''.join(lines) for i,lines in grouped.items()}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('rank',type=Path)
    ap.add_argument('--output',type=Path)
    a=ap.parse_args()
    raw=build(a.rank)
    if a.output:
        with a.output.open('xb') as out:
            out.write(gzip.compress(raw,mtime=0))
    else:
        require(raw==gzip.decompress(BANK.read_bytes()),'bank mismatch')
    print('verified',len(raw.splitlines()),'physical CPU solutions')
