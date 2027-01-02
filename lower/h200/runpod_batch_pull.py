"""Copy each family separately to keep Runpod responses below the size limit."""
import argparse
from pathlib import Path
import re
import time

from batch_payload import FAMILIES
from runpod_guard import Runpod, validate
import runpod_pull

TEMPLATE=runpod_pull.REMOTE
# The per-shard JSON is already stored in the immutable receipts. Retain
# progress records in the copied log so it stays within the tool output limit.
TEMPLATE=TEMPLATE.replace(
    "            if p.is_file() and not p.is_symlink():\n                out.add(p,arcname=name,recursive=False)",
    """            if p.is_file() and not p.is_symlink():
                if name=='search.log':
                    lines=p.read_text().splitlines(keepends=True)
                    data=''.join(s for s in lines if s.split(' ',1)[0] in
                        ('start','seeded','cpu-seeded','cpu-starting','cpu-ready',
                         'cpu-attempt','cpu-disabled','cpu-added','cpu-assisted',
                         'progress','sufficient','completed','review',
                         'supplied','witnessed','candidate')).encode()
                    info=tarfile.TarInfo(name)
                    info.size=len(data)
                    out.addfile(info,io.BytesIO(data))
                else:
                    out.add(p,arcname=name,recursive=False)""")


def select_family(family):
    runpod_pull.REMOTE=TEMPLATE.replace('axis1245',f'axis{family}')
    runpod_pull.PATTERN=re.compile(
        rf'data/search/axis{family}\.(22|23)/(plan|ahead|assist|[0-9]{{7}})\.json')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pod')
    ap.add_argument('name')
    ap.add_argument('dest',type=Path)
    args=ap.parse_args()
    validate(args.pod,args.name)
    args.dest.mkdir(parents=True,exist_ok=True)
    call=Runpod()
    try:
        while True:
            try:
                counts=[]
                states=[]
                for family in FAMILIES:
                    select_family(family)
                    count,done=runpod_pull.copy(call,args.pod,args.name,args.dest)
                    counts.append(count)
                    states.append(done)
                print(time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime()),
                      'receipts',counts,'finished',all(states),flush=True)
                if all(states):
                    print('snapshots copied; pod retained',flush=True)
                    return 0
            except ValueError:
                print('identity or data validation failed; guard remains armed',flush=True)
                return 2
            except Exception as exc:
                print('copy retry',type(exc).__name__,flush=True)
            time.sleep(120)
    finally:
        call.close()


if __name__=='__main__':
    raise SystemExit(main())
