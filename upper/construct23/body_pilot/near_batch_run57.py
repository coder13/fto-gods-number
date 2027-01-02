"""Run bounded positive-only passes on the frozen near-family batch."""
import subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
P=HERE/'near-batch57'
def read(p):return dict(l.split() for l in p.read_text().splitlines())
def main():
    targets=read(P/'targets.tsv');done=set()
    for seconds in (3,15,90,300):
        ids=set(targets)-done
        if not ids:break
        out=P/f'direct-{seconds}s.tsv'
        assert not out.exists(),f'Existing output {out}; inspect before resuming'
        idfile=P/f'unknown-before-{seconds}s.ids'
        idfile.write_text(''.join(k+'\n' for k in sorted(ids)))
        cmd=[sys.executable,'-B',str(TOP/'residual23/direct.py'),str(out),'--tables',
             '/private/tmp/fto-construct23-tables','--targets',str(P/'targets.tsv'),
             '--ids',str(idfile),'--ms',str(seconds*1000)]
        t=time.monotonic()
        with (P/f'screen-{seconds}s.log').open('w') as log:
            subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
        found=set(read(out));assert found<=ids
        done.update(found)
        print(seconds,'seconds pass:',len(found),'new,',len(targets)-len(done),'unknown, wall',round(time.monotonic()-t,2),flush=True)
    subprocess.run([sys.executable,'-B',str(HERE/'near_batch57.py'),'finish'],check=True)
if __name__=='__main__':main()
