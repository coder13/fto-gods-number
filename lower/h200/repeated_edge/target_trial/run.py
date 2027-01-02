"""Run the bounded GPU search on a prepared, hash-pinned task file."""
import argparse,hashlib,json,subprocess,time
from pathlib import Path
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1<<20):h.update(b)
 return h.hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--cap',type=int,default=20000);a=p.parse_args()
 root=Path(__file__).resolve().parent
 if a.cap!=20000:raise ValueError('pinned cap')
 spec=json.loads((root/'manifest.json').read_text())
 for n,h in spec['sha256'].items():
  if sha(root/n)!=h:raise ValueError('payload digest '+n)
 t=time.perf_counter()
 subprocess.run(['nvcc','-O3','-arch=sm_89',str(root/'search.cu'),'-o','/tmp/fto-target-search'],check=True)
 compile_s=time.perf_counter()-t
 runs=[]
 for i in range(3):
  t=time.perf_counter()
  r=subprocess.run(['/tmp/fto-target-search',str(root/'tasks.bin'),'/tmp/fto-target-results.bin',str(a.cap)],capture_output=True,text=True,check=True)
  digest=sha(Path('/tmp/fto-target-results.bin'))
  if digest!=spec['oracle_sha256']:raise ValueError('CPU oracle mismatch')
  runs.append(dict(wall_s=time.perf_counter()-t,device=r.stderr.strip(),sha256=digest))
 report=dict(compile_s=compile_s,runs=runs,scope='Fixed-prefix bounded search only; repeated scans add no coverage.')
 Path('/tmp/fto-target-report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report),flush=True)
if __name__=='__main__':main()
