"""Continue a ranked pilot queue on a compact GPU, one family at a time.

Run inside the extracted handoff. Do not modify its seeds during the run.
Each completed family gets a separately checked ledger. Keep interrupted
job directories in place for a restart with the same binary and sources.
"""
import argparse
import csv
import subprocess
import sys
from pathlib import Path
from time import monotonic

from ledger import verify
from model import require, solved, play
from run import parse

HERE=Path(__file__).resolve().parent


def run(a):
    start=monotonic()
    order=list(map(int,(a.root/'final/jobs').read_text().split()))
    catalogue=a.root/'catalogue'
    bases={i:r.split()[2] for i,r in enumerate(catalogue.read_text().splitlines(),31)}
    require(len(order)==len(set(order)) and set(order)<=bases.keys(),'invalid queue')
    seed=a.root/'data/pilot'
    require(seed.is_dir(),'pilot bundle')
    known=set()
    for path in a.prior:
        with (path/'index.tsv').open() as f:
            for r in csv.DictReader(f,delimiter='\t'):
                i=int(r['family'])
                if i in order:
                    check(i,bases[i],path)
                    known.add(i)
    for i in order:
        if i in known: continue
        folder=a.dest/str(i)
        ledger=folder/'ledger'
        if (ledger/'index.tsv').exists():
            check(i,bases[i],ledger)
            continue
        left=int(a.seconds-(monotonic()-start))
        if left<60: return 2
        folder.mkdir(exist_ok=True,parents=True)
        log=folder/'fleet.log'
        path=folder/'search'
        args=[path,i,'--extra',catalogue,'--seed',seed,'--radius',10,'--batch',8192,
              '--tight','--merge','--seconds',left,'--engine',a.engine,
              '--reserve-mib',a.reserve_mib]
        print('search',i,'seconds left',left,flush=True)
        rc=call(log,'fleet.py',*args)
        log.with_suffix('.rc').write_text(str(rc)+'\n')
        if rc: return rc
        audit=folder/'audit.log'
        require(not call(audit,'fleet_audit.py',path,log,'--seed',seed),'audit failed')
        if 'review required' in log.read_text() or 'verified 11520 distinct positions' not in audit.read_text():
            print('review before proceeding',i,flush=True)
            return 4
        require(not call(folder/'ledger.log','ledger.py',ledger,'--workers',1,
                         '--runs',path,'--extra',catalogue),'ledger failed')
        check(i,bases[i],ledger)
        print('verified',i,flush=True)
    return 0


def check(i,base,folder):
    row=verify(i,(folder/f'{i}.txt.gz').read_bytes())
    require(row[2]==play(solved,parse(base))[24:].hex(),'wrong body')


def call(log,script,*args):
    with log.open('w') as f:
        return subprocess.run([sys.executable,'-Bu',HERE/script,*map(str,args)],
                              stdout=f,stderr=subprocess.STDOUT).returncode


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--engine',type=Path,required=True)
    ap.add_argument('--seconds',type=int,default=43200)
    ap.add_argument('--reserve-mib',type=int,default=1024)
    ap.add_argument('--prior',nargs='*',type=Path,default=[])
    raise SystemExit(run(ap.parse_args()))
