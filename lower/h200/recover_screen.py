"""Re-run likely positive rows in short batches before a long screen ends.

The CPU solver buffers successful words until the end of each input file.
A line absent from the miss log before its last recorded input is only a
hint. Keep the explicit re-solved words and run fixed_verify.py afterwards.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import subprocess
import time
from model import require


def hints(folder):
    for file in sorted(folder.glob('in-??')):
        rows=file.read_text().splitlines()
        order={line.split()[0]:j for j,line in enumerate(rows)}
        misses=set()
        for line in file.with_suffix('.log').read_text().splitlines():
            if line.startswith('uncovered ') and line.split()[-1] in order:
                misses.add(order[line.split()[-1]])
        for j in range(max(misses,default=-1)):
            if j not in misses:
                yield rows[j]


def batch(job):
    folder,number,rows,depth,limit=job
    path=folder/f'batch-{number:04d}'
    path.write_text(''.join(row+'\n' for row in rows))
    with path.with_suffix('.log').open('w') as log:
        result=subprocess.run(['./anchors','--probe31','words.bin','--all-file',
                               str(path),'23',str(depth),str(limit),'flex'],
                              stdout=subprocess.PIPE,stderr=log,text=True,check=True)
    require(len(result.stdout.splitlines())==len(rows),'check solver options or log')
    path.with_suffix('.tsv').write_text(result.stdout)
    return len(rows)


def recover(a):
    a.dest.mkdir()
    seen={line.split('\t')[0] for d in a.skip for p in d.glob('*.tsv')
          for line in p.read_text().splitlines()}
    number=0
    with ThreadPoolExecutor(a.workers) as pool:
        while True:
            finished=a.source.with_suffix('.rc').exists()
            todo=[row for row in hints(a.source) if row.split()[0] not in seen]
            if not todo:
                if finished: break
                time.sleep(3)
                continue
            tasks=[]
            for j in range(0,len(todo),a.size):
                rows=todo[j:j+a.size]
                tasks.append((a.dest,number,rows,a.depth,a.cap))
                number+=1
            print('recovered',sum(pool.map(batch,tasks)),'of',len(todo),flush=True)
            seen.update(row.split()[0] for row in todo)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--workers',type=int,default=4)
    ap.add_argument('--size',type=int,default=12)
    ap.add_argument('--depth',type=int,default=13)
    ap.add_argument('--cap',type=int,default=600000)
    ap.add_argument('--skip',type=Path,nargs='*',default=[])
    recover(ap.parse_args())
