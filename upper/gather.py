"""Gather and replay verified solutions in small batches.

Run from the directory containing phase1.bin. The remote directory should
already contain witness, anchors.bin and relative.bin. The machine running
this script reconstructs the solutions and checks every result. Work files
are confined to the specified subdirectory on each host.
"""
from argparse import ArgumentParser
from pathlib import Path
import re
import subprocess
import time


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('host')
    parser.add_argument('remote')
    parser.add_argument('folder')
    parser.add_argument('depth', type=int, choices=range(10,16))
    parser.add_argument('cutoff', type=int, help='Unix timestamp')
    parser.add_argument('sources', nargs='+', type=Path)
    parser.add_argument('--batch', type=int, default=80000)
    a = parser.parse_args()
    assert re.fullmatch('[a-zA-Z0-9_.@-]+', a.host) and not a.host.startswith('-')
    assert re.fullmatch('/[a-zA-Z0-9_./-]+', a.remote)
    assert re.fullmatch('[a-zA-Z][a-zA-Z0-9_-]*', a.folder)
    root = Path(a.folder)
    remote = f'{a.remote}/{a.folder}'
    anchors = Path(__file__).resolve().parent / 'target/release/anchors'
    def run(cmd, cwd=None, **kw):
        remaining = a.cutoff - time.time()
        if remaining < 30:
            raise SystemExit('Stopped at deadline')
        subprocess.run(cmd, cwd=cwd, timeout=remaining, check=True, **kw)
    rows = {}
    for f in a.sources:
        for line in f.read_text().splitlines():
            raw, count = line.split()
            assert re.fullmatch('[0-7]{72}',raw) and raw not in rows
            rows[raw] = int(count)
    root.mkdir(exist_ok=True)
    run(['ssh', a.host, f'cd {a.remote} && mkdir -p {a.folder} && cd {a.folder} && '
         'ln -sf ../anchors.bin ../relative.bin .'])
    names = sorted(rows)
    missing = []
    for first in range(0,len(rows),a.batch):
        part = names[first:first+a.batch]
        job = root/f'b{first:07}'
        job.mkdir(exist_ok=True)
        answers = job/'checked.tsv'
        if not answers.exists():
            if not (job/'phase1.bin').exists():
                (job/'phase1.bin').symlink_to(Path('phase1.bin').resolve())
            (job/'starts.txt').write_text(''.join(x+'\n' for x in part))
            run([anchors,'--requests','starts.txt'], job)
            run(['scp','-q',job/'queries.bin',a.host+':'+remote+'/queries.bin'])
            run(['ssh',a.host,f'cd {remote} && timeout 900 ../witness {a.depth}'])
            run(['scp','-q',a.host+':'+remote+'/answers.bin',job])
            run([anchors,'--recover'], job)
            (job/'recovered.tsv').rename(answers)
        assert (job/'starts.txt').read_text().splitlines()==part
        solved=[l.split('\t')[0] for l in answers.read_text().splitlines()]
        assert len(set(solved))==len(solved) and set(solved)<=set(part)
        missing.extend(sorted(set(part)-set(solved)))
        print('batch',first,'requested',len(part),'recovered',len(solved),flush=True)
    (root/'left.txt').write_text(''.join(f'{x} {rows[x]}\n' for x in missing))
    print('remaining',len(missing),'weight',sum(rows[x] for x in missing),flush=True)


if __name__=='__main__':
    main()
