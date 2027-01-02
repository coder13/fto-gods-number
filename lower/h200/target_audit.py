"""Independently replay the positive witnesses used by a target-23 search."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from run import read, require

HERE=Path(__file__).resolve().parent


def audit(root,family):
    dirs=[]
    for kind in ('pilot','search'):
        for depth in (22,23):
            folder=root/kind/f'axis{family}.{depth}'
            if (folder/'plan.json').is_file() and any(folder.glob('[0-9]*.json')):
                dirs.append(folder)
    require(dirs,'no receipts')
    base=read(dirs[0]/'plan.json')['base']
    with TemporaryDirectory(prefix='fto-audit-') as tmp:
        out=Path(tmp)/'combined.tsv'
        opts=[]
        for folder in dirs[1:]:
            require(read(folder/'plan.json')['base']==base,'mixed family')
            opts.extend(['--also',folder])
        extra=root/'pilot'/f'axis{family}.tsv'
        if extra.is_file():
            opts.extend(['--extra',extra])
        from cpu_assist import supplied
        cpu=list(supplied(root/'search'/f'axis{family}.23',family,base))
        if cpu:
            path=Path(tmp)/'cpu.tsv'
            path.write_text(''.join(raw+'\t'+word+'\n' for _,(raw,word) in cpu))
            opts.extend(['--extra',path])
        subprocess.run([sys.executable,'-B',HERE/'audit_rows.py',dirs[0],
                        '--mode','partial','--output',out,*opts],
                       check=True,stdout=subprocess.DEVNULL)
        result=subprocess.check_output([sys.executable,'-B',HERE/'union_check.py',
                                        out,'--base',base],text=True)
        print('audited',family,result.strip(),flush=True)


def announcements(log,offset,finished):
    # The worker appends newline-terminated records. Re-read any partial
    # final line on the next poll instead of skipping a split announcement.
    if not log.exists():
        return offset,[]
    with log.open('rb') as f:
        f.seek(offset)
        data=f.read()
    if not finished:
        data=data[:data.rfind(b'\n')+1]
    jobs=[]
    for line in data.splitlines():
        if line.startswith(b'supplied '):
            jobs.append(int(line.split()[1]))
    return offset+len(data),jobs


def watch(root,log,done):
    seen={}
    offset=0
    with ThreadPoolExecutor(max_workers=2) as pool:
        while True:
            # Sample termination first so a racing last write triggers
            # a final drain before we return.
            finished=done.exists()
            offset,jobs=announcements(log,offset,finished)
            for i in jobs:
                if i not in seen:
                    seen[i]=pool.submit(audit,root,i)
            for future in seen.values():
                if future.done():
                    future.result()
            if finished:
                break
            time.sleep(2)
        for future in seen.values():
            future.result()


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('log',type=Path)
    ap.add_argument('done',type=Path)
    a=ap.parse_args()
    watch(a.root,a.log,a.done)
