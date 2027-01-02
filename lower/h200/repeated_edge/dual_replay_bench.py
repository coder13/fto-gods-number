"""Compare native batch replay with the existing independent Python dual check."""
import argparse,csv,gzip,hashlib,json,subprocess,tempfile,time
from pathlib import Path
import benchmark as B
from extend23 import check
from dual_replay import tables
from model import moves,frames
from positive import convert,stickers32

HERE=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path,help='frozen repeated-edge v2 evidence.tar.gz')
    p.add_argument('output',type=Path)
    p.add_argument('--rounds',type=int,default=2)
    a=p.parse_args()
    if a.rounds<1 or a.output.exists():p.error('fresh output and positive rounds required')
    import tarfile
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        # Read only the three frozen serial witness files, without extracting paths.
        rows=[]
        with tarfile.open(a.archive) as tar:
            for pair in (0,1,38):
                suffix=f'serial/pair-{pair:02}/verified.tsv.gz'
                matches=[m for m in tar.getmembers() if m.name.lstrip('./').endswith(suffix)]
                if len(matches)!=1:raise ValueError(f'archive member {suffix}')
                with tar.extractfile(matches[0]) as raw,gzip.GzipFile(fileobj=raw) as z:
                    for row in csv.DictReader((l.decode() for l in z),delimiter='\t'):
                        x=bytes.fromhex(row['position'])
                        w=tuple(int(c,16) for c in row['solution'])
                        if len(x)!=60 or len(w)>23:raise ValueError('record')
                        rows.append((x,w))
        if not rows:raise ValueError('empty')
        t=time.perf_counter()
        (d/'tables').write_bytes(tables())
        with (d/'records').open('wb') as f:
            for x,w in rows:f.write(x+bytes([len(w)])+bytes(w)+bytes(23-len(w)))
        prep=time.perf_counter()-t
        t=time.perf_counter()
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'dual_replay.cpp'),'-o',str(d/'verify')],check=True)
        compile_s=time.perf_counter()-t
        def native(path):
            return int(subprocess.check_output([d/'verify',d/'tables',path],text=True))
        # Reject corrupted states, invalid moves, and truncated records.
        valid=(d/'records').read_bytes()[:84]
        for bad in (bytes([255])+valid[1:],valid[:60]+bytes([24])+valid[61:],valid[:-1]):
            (d/'bad').write_bytes(bad)
            if subprocess.run([d/'verify',d/'tables',d/'bad'],capture_output=True).returncode==0:
                raise ValueError('corrupt record accepted')
        runs=[]
        for i in range(a.rounds):
            for variant in (('python','native') if i%2==0 else ('native','python')):
                t=time.perf_counter()
                if variant=='python':
                    for x,w in rows:check(x,w)
                    count=len(rows)
                else:count=native(d/'records')
                if count!=len(rows):raise ValueError('count mismatch')
                runs.append(dict(round=i,variant=variant,seconds=time.perf_counter()-t,count=count))
        report=dict(scope='Dual replay only on frozen v2 serial witnesses; no search or GPU timing.',
            archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),
            records_sha256=hashlib.sha256((d/'records').read_bytes()).hexdigest(),
            prepare_seconds=prep,compile_seconds=compile_s,corruption_controls=3,runs=runs)
        a.output.write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report,indent=2))
if __name__=='__main__':main()
