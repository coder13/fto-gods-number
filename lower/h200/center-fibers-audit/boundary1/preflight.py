"""Bounded, stratified native decision preflight for boundary1."""
from pathlib import Path
from hashlib import sha256
from tempfile import mkdtemp
import json,os,signal,subprocess,time
HERE=Path(__file__).resolve().parent
H200=HERE.parents[1]
FIRST,COUNT,STRIDE,SECONDS=6514,32,13027,240
def main():
    work=Path(mkdtemp(prefix='fto-boundary1-'))
    out=work/'run'
    cmd=['python3','-B',str(H200/'single_target.py'),'run',str(HERE/'case.tsv'),
         '--out',str(out),'--base','8','--left','2','--right','3',
         '--threads','2','--first',str(FIRST),'--count',str(COUNT),'--stride',str(STRIDE)]
    start=time.monotonic()
    with (work/'driver.out').open('w') as f,(work/'driver.err').open('w') as e:
        p=subprocess.Popen(cmd,stdout=f,stderr=e,start_new_session=True)
        try:
            code=p.wait(timeout=SECONDS)
            status='finished' if code==0 else 'failed'
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGTERM)
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid,signal.SIGKILL);p.wait()
            code=p.returncode;status='timeout'
    report=dict(status=status,exit_code=code,wall_seconds=round(time.monotonic()-start,3),
                first=FIRST,count=COUNT,stride=STRIDE,wall_cap_seconds=SECONDS,
                case_sha256=sha256((HERE/'case.tsv').read_bytes()).hexdigest(),
                work_directory=str(work),
                scope='Stratified sample of edge buckets only; no unrestricted exclusion.')
    if status=='finished':
        report['receipt']=json.loads((out/'receipt.json').read_text())
        for n in ('run.log','run.err','run.exit','buckets.tsv','receipt.json'):
            (HERE/('sample-'+n)).write_bytes((out/n).read_bytes())
    else:
        for n in ('run.log','run.err','buckets.tsv'):
            if (out/n).exists():(HERE/('partial-'+n)).write_bytes((out/n).read_bytes())
        report['driver_error']=(work/'driver.err').read_text()[-4000:]
    (HERE/'sample-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='receipt'},indent=2))
if __name__=='__main__':main()
