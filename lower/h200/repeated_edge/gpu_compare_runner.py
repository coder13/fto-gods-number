"""Standalone GPU benchmark. The local CPU oracle is included in the payload."""
import argparse,hashlib,json,os,subprocess,time
from pathlib import Path

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(cmd,**kw):return subprocess.run(list(map(str,cmd)),check=True,**kw)
def main():
    p=argparse.ArgumentParser();p.add_argument('--rounds',type=int,default=12);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert 1<=a.rounds<=100
    root=Path(__file__).resolve().parent;out=a.output;out.mkdir(parents=True,exist_ok=False)
    manifest=json.loads((root/'manifest.json').read_text())
    cap=run(['nvidia-smi','--query-gpu=compute_cap','--format=csv,noheader'],capture_output=True,text=True).stdout.strip().replace('.','')
    assert cap in ('80','86','89','90','100','120','121'),cap
    gpu=run(['nvidia-smi','--query-gpu=name,memory.total,driver_version','--format=csv,noheader'],capture_output=True,text=True).stdout.strip()
    start=time.perf_counter()
    run(['nvcc','-O3','--expt-relaxed-constexpr',f'-arch=sm_{cap}',root/'repeated_edge/scan_replay.cu','-o',out/'scan'])
    compile_s=time.perf_counter()-start
    records=[]
    with (out/'gpu-usage.csv').open('w') as usage:
        monitor=subprocess.Popen(['nvidia-smi','--query-gpu=timestamp,utilization.gpu,memory.used,power.draw','--format=csv,noheader,nounits','-lms','200'],stdout=usage,stderr=subprocess.DEVNULL)
        try:
            for iteration in range(a.rounds+1):
                for id in ('248862','99549'):
                    case=root/id;spec=manifest['cases'][id]
                    assert sha(case/'input.bin')==spec['input_sha256'] and sha(case/'tokens.bin')==spec['tokens_sha256']
                    dest=out/'hits.txt';t=time.perf_counter()
                    q=run([out/'scan',case/'input.bin','0',case/'tokens.bin',dest],capture_output=True,text=True)
                    elapsed=time.perf_counter()-t
                    assert sha(dest)==spec['oracle_sha256'],(id,iteration,'CPU oracle mismatch')
                    records.append(dict(dataset=id,iteration=iteration,wall_s=elapsed,device=q.stderr.strip(),oracle_match=True))
        finally:
            monitor.terminate();monitor.wait(timeout=5)
    report=dict(gpu=gpu,compute_cap=cap,compile_s=compile_s,records=records,
                total_s=time.perf_counter()-start,scope='Repeated identical token prefixes; unique coverage counted once.')
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(gpu=gpu,compile_s=compile_s,records=len(records),total_s=report['total_s'])),flush=True)
if __name__=='__main__':main()
