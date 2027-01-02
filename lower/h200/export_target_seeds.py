"""Export selected positive pilot receipts from Bespin for an A40 batch."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import subprocess

REMOTE = """import tarfile,sys,pathlib,json
ids=json.loads(sys.argv[1])
root=pathlib.Path('/var/tmp/fto-lower.i6WoLzDx/dfs24/handoff/data/pilot')
with tarfile.open(fileobj=sys.stdout.buffer,mode='w|gz',format=tarfile.USTAR_FORMAT) as t:
 for i in ids:
  for d in (22,23):
   folder=root/f'axis{i}.{d}'
   if folder.is_dir():
    for p in sorted(folder.glob('*.json')):
     t.add(p,arcname=str(p.relative_to(root)),recursive=False)
"""


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('jobs',type=Path,help='JSON array of family numbers')
    ap.add_argument('output',type=Path)
    a=ap.parse_args()
    ids=json.loads(a.jobs.read_text())
    if not ids or len(set(ids))!=len(ids) or any(type(i)!=int or i<31 for i in ids):
        raise ValueError('invalid jobs')
    cmd='python3 -B -c '+shlex.quote(REMOTE)+' '+shlex.quote(json.dumps(ids))
    with a.output.open('xb') as f:
        subprocess.run(['ssh','bespin',cmd],stdout=f,check=True)
    print(a.output,hashlib.sha256(a.output.read_bytes()).hexdigest())


if __name__=='__main__':
    main()
