"""Compact through-23 positive solutions from staged or historical target runs.

Combines GPU witnesses and the physically checked CPU bank. Replay every
corner on both models using ledger.verify before publishing a family file.
No missing shard or position provides evidence of a lower bound.
"""
import argparse
import gzip
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from audit_rows import extra_words
from ledger import verify
from model import (corner_tree,identity,moves,play,require,solved,
                   stabilizer,step)
from pilot_rows import load_rows
from positive_bank import HERE,select
from run import fmt,parse


@lru_cache(None)
def catalogue_bases():
    with gzip.open(HERE/'results/pilot24/catalogue.gz','rt') as f:
        return {i:s.split()[2] for i,s in enumerate(f,31)}


def verify_family(i,data):
    """Require a valid ledger for this exact target catalogue entry."""
    bases=catalogue_bases()
    require(type(i)==int and i in bases,'unknown target family')
    expected=play(solved,parse(bases[i]))[24:].hex()
    record=verify(i,data)
    require(record[2]==expected,'target ledger body mismatch')
    return record


def collect(i,base,search,pilot,extra):
    body=play(solved,parse(base))[24:]
    def candidates():
        for folder in (pilot,search):
            for d in (22,23):
                src=folder/f'axis{i}.{d}'
                if (src/'plan.json').is_file():
                    yield from load_rows(src,base,d,for_ledger=True)[1].items()
        if extra:
            yield from extra_words(extra,body)
        from cpu_assist import supplied
        for rows,_ in supplied(search/f'axis{i}.23',i,base):
            yield from rows.items()
    return assemble(i,base,candidates())


def assemble(i,base,candidates):
    """Compact supplied words, then replay all positions on both models."""
    body=play(solved,parse(base))[24:]
    words={}
    for key,w in candidates:
        if key not in words or (len(w),w)<(len(words[key]),words[key]):
            words[key]=w
    actions=[]
    for p,c in stabilizer(base)[0]:
        inv=bytes(p.index(j) for j in identity)
        actions.append((p,c,[moves.index(step(inv,step(m,p))) for m in moves]))
    out={}
    for key in sorted(words,key=lambda k:(len(words[k]),k)):
        row=bytes.fromhex(key)
        if row in out: continue
        for p,c,t in actions:
            dest=step(c,step(row,p[:24]))
            out.setdefault(dest,[t[m] for m in words[key]])
    require(set(out)==set(corner_tree()),f'family {i} incomplete: {len(out)} rows')
    data=gzip.compress(('FTO1 '+body.hex()+'\n'+''.join(fmt(out[k])+'\n'
                         for k in sorted(out))).encode(),mtime=0)
    return data,verify_family(i,data)


def main(a):
    require(__debug__ and min(a.families)>=31,'additional families only')
    bases=catalogue_bases()
    bank=select(set(a.families))
    a.dest.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        for i in a.families:
            extra=None
            if f'data/pilot/axis{i}.tsv' in bank:
                extra=Path(tmp)/f'axis{i}.tsv'
                extra.write_bytes(bank[f'data/pilot/axis{i}.tsv'])
            data,record=collect(i,bases[i],a.search,a.pilot,extra)
            path=a.dest/f'{i}.txt.gz'
            with path.open('xb') as out: out.write(data)
            print(*record,sep='\t',flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pilot',type=Path,required=True)
    ap.add_argument('--search',type=Path,required=True)
    ap.add_argument('--dest',type=Path,required=True)
    ap.add_argument('families',type=int,nargs='+')
    main(ap.parse_args())
