"""Compare chunked and scalar dual replay on frozen, identical witnesses."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import time

from dual_replay import tables
from extend23 import check

HERE=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--rounds',type=int,default=3)
    args=parser.parse_args()
    if args.output.exists() or args.rounds<1:
        parser.error('fresh output and positive rounds required')
    start=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        rows=[]
        source_hash=hashlib.sha256()
        def consume(raw):
            with gzip.GzipFile(fileobj=raw) as zipped:
                for row in csv.DictReader((l.decode() for l in zipped),delimiter='\t'):
                    x=bytes.fromhex(row['position'])
                    w=tuple(int(c,16) for c in row['solution']) if row['solution']!='-' else ()
                    if len(x)!=60 or len(w)>23:raise ValueError('record')
                    rows.append((x,w))
        if args.archive.is_dir():
            files=sorted(args.archive.glob('pair-*/verified.tsv.gz'))
            if len(files)!=48:raise ValueError('expected 48 pair files')
            for path in files:
                source_hash.update(path.parent.name.encode())
                source_hash.update(hashlib.sha256(path.read_bytes()).digest())
                with path.open('rb') as raw:consume(raw)
        else:
            source_hash.update(args.archive.read_bytes())
            with tarfile.open(args.archive) as tar:
                for pair in (0,1,38):
                    suffix=f'serial/pair-{pair:02}/verified.tsv.gz'
                    members=[m for m in tar.getmembers() if m.name.lstrip('./').endswith(suffix)]
                    if len(members)!=1:raise ValueError(suffix)
                    with tar.extractfile(members[0]) as raw:consume(raw)
        if not rows:raise ValueError('empty')
        # Independent geometric checks in addition to the native implementations.
        for x,w in rows[::max(1,len(rows)//64)]:
            check(x,w)
        (d/'tables').write_bytes(tables())
        with (d/'records').open('wb') as f:
            for x,w in rows:f.write(x+bytes([len(w)])+bytes(w)+bytes(23-len(w)))
        prep=time.perf_counter()-start
        builds={}
        for label,source in [('scalar','dual_replay.cpp'),('chunk','chunk_replay.cpp')]:
            t=time.perf_counter()
            subprocess.run(['c++','-O3','-std=c++17',str(HERE/source),'-o',str(d/label)],check=True)
            builds[label]=time.perf_counter()-t
        variants=[('scalar',[])]+[(f'chunk{k}',[str(k)]) for k in (1,2,3,4)]
        def run(label,extra,path):
            exe=d/('scalar' if label=='scalar' else 'chunk')
            return subprocess.run([exe,d/'tables',path,*extra],capture_output=True,text=True)
        valid=(d/'records').read_bytes()[:84]
        for bad in (bytes([255])+valid[1:],valid[:60]+bytes([24])+valid[61:],valid[:-1]):
            (d/'bad').write_bytes(bad)
            for label,extra in variants:
                if run(label,extra,d/'bad').returncode==0:raise ValueError('corrupt record accepted')
        runs=[]
        for i in range(args.rounds):
            for label,extra in (variants if i%2==0 else list(reversed(variants))):
                t=time.perf_counter()
                r=run(label,extra,d/'records')
                elapsed=time.perf_counter()-t
                if r.returncode or int(r.stdout)!=len(rows):raise ValueError((label,r.stderr))
                runs.append(dict(round=i,variant=label,seconds=elapsed))
        report=dict(scope='CPU dual replay on identical frozen serial witnesses. Includes process and chunk table setup. Excludes search, GPU, and archive preparation from run times.',
                    source_sha256=source_hash.hexdigest(),
                    records_sha256=hashlib.sha256((d/'records').read_bytes()).hexdigest(),
                    records=len(rows),preparation_s=prep,compile_s=builds,
                    geometric_python_checks=len(rows[::max(1,len(rows)//64)]),
                    corruption_controls=3,runs=runs)
    with args.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
