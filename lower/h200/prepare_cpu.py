"""Prepare immutable CPU witnesses for upcoming target families on another host."""
import argparse
import csv
import gzip
from pathlib import Path
from time import monotonic

from cpu_assist import bundle,checked,helper,supplied
from model import require
from positive_bank import HERE,select
from run import write
from target_ledger import catalogue_bases


def targets(jobs):
    selected=set(jobs)
    previous={line.split(b'\t')[0].decode() for data in select(selected).values()
              for line in data.splitlines()}
    rows={i:[] for i in jobs}
    with gzip.open(HERE/'results/pilot24/targets.tsv.gz','rt') as f:
        for row in csv.DictReader(f,delimiter='\t'):
            i=int(row['family'])
            raw=row['stickers']
            if i in selected and raw not in previous:
                rows[i].append((row['corner'],raw))
    return rows


def prepare(args):
    jobs=args.families
    bases=catalogue_bases()
    require(__debug__ and len(set(jobs))==len(jobs) and set(jobs)<=bases.keys(),
            'expected distinct additional families')
    queue=targets(jobs)
    start=monotonic()
    with helper(args.binary,args.tables,args.threads,args.ms) as proc:
        require(proc.stdout.readline()==b'ready\n','CPU handshake')
        for i in jobs:
            folder=args.dest/f'axis{i}.23'
            dest=folder/'ahead.json'
            if dest.exists():
                list(supplied(folder,i,bases[i]))
                print('already checked',i,flush=True)
                continue
            words={}
            for key,raw in queue[i]:
                require(proc.stdin.write((raw+'\n').encode('ascii'))==73,'CPU request')
                reply=proc.stdout.readline()
                require(reply.endswith(b'\n'),'CPU stopped')
                echo,word=reply[:-1].decode('ascii').split('\t')
                require(echo==raw,'CPU echo')
                if not word: continue
                checked(bases[i],key,raw,word)
                words[key]=[raw,word]
            if words:
                folder.mkdir(parents=True,exist_ok=True)
                write(dest,bundle(i,bases[i],words))
            print('checked',i,'positive',len(words),'of',len(queue[i]),
                  'elapsed',round(monotonic()-start,3),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--binary',type=Path,required=True)
    ap.add_argument('--tables',type=Path,required=True)
    ap.add_argument('--threads',type=int,default=2)
    ap.add_argument('--ms',type=int,default=1800)
    ap.add_argument('--dest',type=Path,required=True)
    ap.add_argument('families',type=int,nargs='+')
    prepare(ap.parse_args())
