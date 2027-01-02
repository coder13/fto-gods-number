"""Launch prepared, capped A40 batches with non-destructive local helpers.

Existing receipts cause a refusal. A failed upload must be retried against
the recorded pod, never by creating another rental.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
SCRIPTS=ROOT/'lower/h200'


def detached(args,log):
    with log.open('ab',buffering=0) as f:
        p=subprocess.Popen([sys.executable,'-B',*map(str,args)],cwd=ROOT,
                           stdin=subprocess.DEVNULL,stdout=f,stderr=f,
                           start_new_session=True)
    time.sleep(1)
    if p.poll() is not None:
        raise RuntimeError(f'helper failed, inspect {log}')
    return p.pid


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--outputs',type=Path,required=True)
    ap.add_argument('--plan',type=Path,required=True)
    a=ap.parse_args()
    out=a.outputs.resolve()
    plan=a.plan.resolve()
    workers=range(3,7)
    for n in workers:
        d=out/f'worker{n}'
        if (d/'pod.json').exists() or not (d/'stage.tar.gz').is_file():
            raise ValueError(f'unsafe or missing stage for worker {n}')
    uploads=[]
    for n in workers:
        d=out/f'worker{n}'
        receipt=d/'pod.json'
        subprocess.run([sys.executable,'-B',SCRIPTS/'runpod_target_create.py',
                        '--hours','24','--receipt',receipt],cwd=ROOT,check=True)
        pod=json.loads(receipt.read_text())
        cutoff=datetime.fromisoformat(pod['stop'].replace('Z','+00:00')).timestamp()-300
        observer=detached([SCRIPTS/'runpod_guard.py',pod['id'],pod['name'],
                           str(cutoff),'--observe-only'],d/'observe.log')
        copier=detached([SCRIPTS/'runpod_paged_pull.py',plan/f'worker{n}.json',
                         pod['id'],pod['name'],d/'snapshot','--keep-pod'],d/'pull-safe.log')
        with (d/'upload.log').open('ab',buffering=0) as f:
            p=subprocess.Popen([sys.executable,'-B',SCRIPTS/'runpod_target_upload.py',
                                pod['id'],pod['name'],d/'stage.tar.gz','--seconds','83700'],
                               cwd=ROOT,stdin=subprocess.DEVNULL,stdout=f,stderr=f,
                               start_new_session=True)
        uploads.append((n,p))
        print('worker',n,'observer',observer,'copier',copier,'upload',p.pid,flush=True)
    for n,p in uploads:
        rc=p.wait()
        print('upload',n,'exit',rc,flush=True)
        if rc: raise RuntimeError(f'upload {n} failed; inspect its existing pod receipt')


if __name__=='__main__':
    main()
