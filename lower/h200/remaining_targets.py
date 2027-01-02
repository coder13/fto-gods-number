"""Refresh a proposed target queue by replaying completed families locally.

Supply the emitted JSON file to both target_stage.py and the copier. Only
positive solutions for this exact catalogue body can retire a target.
"""
import argparse
import gzip
import json
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory

from ledger import collect as from_stickers
from model import require
from target_ledger import catalogue_bases, collect, verify_family
from target_stage import HERE, RESULTS, SEED_NAME


def index(path):
    with path.open() as f:
        require(next(f).startswith('family\t'),'missing family header')
        rows={}
        for line in f:
            i,_,file=line.strip().split('\t',2)
            require(int(i) not in rows,'duplicate family record')
            rows[int(i)]=file
        return rows


def historical(archive,i,folder):
    with tarfile.open(archive) as t:
        for entry in t:
            match=SEED_NAME.fullmatch(entry.name)
            if match and int(match[1])==i:
                require(entry.isfile(),'invalid receipt member')
                path=folder/entry.name
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as dest:
                    dest.write(t.extractfile(entry).read())


def recover(i,source,results):
    base=catalogue_bases()[i]
    if source in (f'target-ledgers/{i}.txt.gz',f'positive{i}.txt.gz'):
        return (results/source).read_bytes()
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        physical=root/'replay.tsv'
        if source=='batch1-search.tar.gz':
            with tarfile.open(results/'batch1-replays.tar.gz') as archive:
                entry=archive.getmember(f'replay{i}.tsv')
                require(entry.isfile(),'invalid physical member')
                physical.write_bytes(archive.extractfile(entry).read())
        elif source in (f'replay{i}.tsv.gz',f'search{i}.tar.gz'):
            physical.write_bytes(gzip.decompress((results/f'replay{i}.tsv.gz').read_bytes()))
        elif source in ('hist1112-depth22.tar.gz','target-prefix-1176-1157.tar.gz'):
            historical(results/source,i,root/'search')
            historical(results/'next-batch-seeds.tar.gz',i,root/'pilot')
            return collect(i,base,root/'search',root/'pilot',None)[0]
        else:
            raise ValueError(f'unknown evidence for family {i}')
        data=from_stickers(i,base,[physical])
        require(data is not None,'partial physical ledger')
        return data


def remaining(jobs,results=RESULTS,ledger=HERE/'results/ledger'):
    require(isinstance(jobs,list) and jobs and all(type(i)==int and i in catalogue_bases()
            for i in jobs) and len(set(jobs))==len(jobs),'invalid target list')
    compact=index(ledger/'index.tsv')
    records=index(results/'completed.tsv')
    pending=[]
    for i in jobs:
        if i in compact:
            data=(ledger/f'{i}.txt.gz').read_bytes()
        elif i in records:
            data=recover(i,records[i],results)
        else:
            pending.append(i)
            continue
        record=verify_family(i,data)
        print('verified existing',i,'rows',record[3],'max turns',record[4],flush=True)
    return pending


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('jobs',type=Path)
    ap.add_argument('out',type=Path)
    args=ap.parse_args()
    jobs=json.loads(args.jobs.read_text())
    pending=remaining(jobs)
    with args.out.open('x') as out:
        print(json.dumps(pending),file=out)
    print('proposed',len(jobs),'remaining',len(pending))
    if not pending:
        print('no target search needed')


if __name__=='__main__':
    main()
