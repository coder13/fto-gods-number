"""Prepare or start a checked A40 target-search archive."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tarfile


def prepare(archive,sha,root):
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=sha:
        raise ValueError('archive digest')
    root.mkdir(mode=0o700)
    with tarfile.open(archive,'r:gz') as t:
        for m in t:
            p=Path(m.name)
            if not m.isfile() or p.is_absolute() or '..' in p.parts:
                raise ValueError('unsafe member')
            dest=root/p
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open('xb') as f:
                f.write(t.extractfile(m).read())
            dest.chmod(0o700 if m.name in ('data/bin/engine','data/bin/target-cpu') else 0o600)
    for patch in ('singleton-hash.patch','midrange.patch'):
        with (root/'lower/h200'/patch).open('rb') as f:
            subprocess.run(['patch','-p1','--batch','-F0'],cwd=root,stdin=f,check=True)
    subprocess.run([sys.executable,'-B','-c',"""
import sys
from pathlib import Path
sys.path.insert(0,'lower/h200')
from run import read,validate,digest
engine=digest(Path('data/bin/engine'))
for plan in Path('data/search').glob('axis*/plan.json'):
    p=read(plan)
    validate(p)
    if p['engine']!=engine: raise ValueError('different worker')
"""],cwd=root,check=True)


def start(root,seconds):
    if seconds<=0:
        raise ValueError('invalid time limit')
    wrapper="""
set +e
bash lower/h200/runpod_resume_target.sh
rc=$?
printf '%s\\n' "$rc" > exitcode.tmp
mv exitcode.tmp exitcode
exit "$rc"
"""
    with (root/'output.log').open('xb') as log:
        p=subprocess.Popen(['bash','-c',wrapper],cwd=root,
                           env=dict(os.environ,SEARCH_SECONDS=str(seconds)),
                           stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
                           start_new_session=True)
    print('started',p.pid,flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('archive',type=Path)
    ap.add_argument('sha256')
    ap.add_argument('--root',type=Path,default=Path('/tmp/fto-trial'))
    ap.add_argument('--seconds',type=int)
    a=ap.parse_args()
    prepare(a.archive,a.sha256,a.root)
    if a.seconds is not None:
        start(a.root,a.seconds)
