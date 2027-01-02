"""Interrupt one identified search worker after a supplied-family boundary.

This never calls a provider API or signals a pod, shell, or unrelated process.
The existing supervisor drains audits and the copier retains the pod.
"""
import argparse
import os
from pathlib import Path
import signal
import time


def identity(pid, root):
    proc=Path('/proc')/str(pid)
    try:
        args=(proc/'cmdline').read_bytes().rstrip(b'\0').split(b'\0')
        cwd=(proc/'cwd').resolve(strict=True)
        stat=(proc/'stat').read_text().rsplit(') ',1)[1].split()
        if (cwd!=root.resolve() or b'lower/h200/fleet.py' not in args
                or b'--target-23' not in args or stat[0]=='Z'):
            return None
        return stat[19]
    except (OSError,IndexError):
        return None


def watch(root, family):
    jobs=list(map(int,(root/'families.txt').read_text().split()))
    if jobs.count(family)!=1:
        raise ValueError('boundary absent or repeated')
    matches=[int(p.name) for p in Path('/proc').iterdir() if p.name.isdigit()
             and identity(int(p.name),root) is not None]
    if len(matches)!=1:
        raise ValueError('expected one search worker')
    pid=matches[0]
    stamp=identity(pid,root)
    marker=f'supplied {family} 23 '.encode()
    with (root/'search.log').open('rb') as log:
        print('watching',pid,'boundary',family,flush=True)
        while identity(pid,root)==stamp:
            line=log.readline()
            if line.startswith(marker):
                if identity(pid,root)!=stamp:
                    raise ValueError('worker identity changed')
                os.kill(pid,signal.SIGINT)
                print('interrupted search worker',pid,'after',family,flush=True)
                for _ in range(30):
                    if identity(pid,root)!=stamp:
                        return
                    time.sleep(1)
                if identity(pid,root)==stamp:
                    os.kill(pid,signal.SIGTERM)
                    print('terminated unresponsive search worker',pid,flush=True)
                return
            if not line:
                time.sleep(2)
    print('worker exited before boundary',flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('family',type=int)
    ap.add_argument('--root',type=Path,default=Path('/tmp/fto-trial'))
    a=ap.parse_args()
    watch(a.root,a.family)
