"""Measure optional native quotienting inside the frozen replay pipeline."""
import argparse
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tarfile
import tempfile
import time


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);run=d/'run';base=d/'base'
        for pair in (0,1,38):
            (run/f'pair-{pair:02}').mkdir(parents=True)
            (base/f'pair-{pair:02}').mkdir(parents=True)
        with tarfile.open(a.archive) as tar:
            for pair in (0,1,38):
                for bank in (0,1):
                    src=f'pipeline/pair-{pair:02}/bank{bank}.hits'
                    (run/f'pair-{pair:02}'/f'group-{bank}.hits').write_bytes(
                        tar.extractfile(src).read())
                src=f'serial/pair-{pair:02}/verified.tsv.gz'
                (base/f'pair-{pair:02}'/'verified.tsv.gz').write_bytes(tar.extractfile(src).read())
        times={'python':[],'native':[]};reference=None
        for i in range(2):
            for mode in (('python','native') if i==0 else ('native','python')):
                out=d/f'{mode}-{i}.json'
                cmd=[sys.executable,'-B',str(Path(__file__).with_name('grouped_verify.py')),
                     str(run),str(base),str(out)]
                if mode=='native':cmd.append('--native-quotient')
                t=time.perf_counter()
                subprocess.run(cmd,check=True,capture_output=True)
                times[mode].append(time.perf_counter()-t)
                result=json.loads(out.read_text())
                for field in ('setup_s','total_s'):result.pop(field)
                if reference is None:reference=result
                if reference!=result:raise ValueError('pipeline result differs')
        report=dict(seconds=times,median_s={k:statistics.median(v) for k,v in times.items()},
                    result=reference,scope='CPU replay and quotient on frozen pipeline hits '
                    'against the three archived serial pairs only. Includes native compilation '
                    'and process startup. Excludes generation and GPU scan.')
        with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
        print(json.dumps(report,indent=2))


if __name__=='__main__':main()
