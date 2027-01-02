"""Compare old vs CPU-seeded stops on baseline depth-23 target receipts.

Only for fresh, tight additional-family runs in the original order. Stops on
any gap in that order. Row counters alone are never accepted as evidence.
Replay every word in each shortened prefix independently with ledger.verify.
"""
import argparse
from itertools import chain
from pathlib import Path
from tempfile import TemporaryDirectory
from audit_rows import extra_words
from campaign import schedule
from check_openings import reduced
from model import close_corners,play,require,solved
from pilot_rows import load_rows
from positive_bank import select
from run import check_receipt,parse,prefix_count,read,receipt
from target_ledger import assemble,catalogue_bases


def compare(i,base,search,pilot,bank):
    src=search/f'axis{i}.23'
    plan=read(src/'plan.json')
    require(plan['base']==base and plan['depth']==23 and plan['split']==4 and
            plan['orbit'] and not plan['pair'] and plan['shards']==prefix_count(plan),
            'wrong target plan')
    root=play(solved,parse(base))
    prior=set()
    covered=set()
    supplied=[]
    for depth in (22,23):
        folder=pilot/f'axis{i}.{depth}'
        if (folder/'plan.json').is_file():
            indices,words=load_rows(folder,base,depth)
            covered.update(close_corners(base,words))
            supplied.extend(words.items())
            if depth==23: prior=indices
    ids=reduced(base)[0]
    order=[ids[j] for j in schedule(len(ids))]
    order.sort(key=lambda j:j in prior)
    cpu=set()
    if bank:
        with TemporaryDirectory() as tmp:
            extra=Path(tmp)/'cpu.tsv'
            extra.write_bytes(bank)
            rows=list(extra_words(extra,root[24:]))
        supplied.extend(rows)
        cpu=close_corners(base,{key for key,_ in rows})
    remaining=cpu-covered
    stop=0 if len(covered)+len(remaining)==11520 else None
    # load_rows scans padded shard names in ascending order. Match its
    # shortest-word and lowest-shard tie break even in scheduling order.
    best={}
    k=0
    for idx in order:
        if len(covered)==11520: break
        f=receipt(src,idx)
        require(f.is_file(),f'family {i}: missing baseline opening {idx}')
        hits=check_receipt(plan,idx,read(f),root)
        additions=close_corners(base,hits.keys()-covered)
        covered.update(additions)
        k+=1
        if stop is None:
            for key,(_,raw) in hits.items():
                candidate=(0 if raw=='-' else len(raw),idx,raw)
                if key not in best or candidate<best[key]:
                    best[key]=candidate
            remaining.difference_update(additions)
            if len(covered)+len(remaining)==11520: stop=k
    require(len(covered)==11520 and stop is not None,'baseline did not close')
    selected=((key,parse(raw)) for key,(_,_,raw) in best.items())
    _,record=assemble(i,base,chain(supplied,selected))
    print('verified',i,'rows',record[3],'original',k,'seeded',stop,flush=True)
    return k,stop


def main(a):
    require(__debug__ and min(a.families)>=31 and len(set(a.families))==len(a.families),
            'distinct additional families only')
    bases=catalogue_bases()
    bank=select(set(a.families))
    pairs=[compare(i,bases[i],a.search,a.pilot,bank.get(f'data/pilot/axis{i}.tsv'))
           for i in a.families]
    old,new=map(sum,zip(*pairs))
    print('total',old,new,'saved',old-new)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pilot',type=Path,required=True)
    ap.add_argument('--search',type=Path,required=True)
    ap.add_argument('families',type=int,nargs='+')
    main(ap.parse_args())
