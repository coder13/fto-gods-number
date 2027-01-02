"""Run the frozen CPU target-ledger ingest pilot in a fresh output directory."""
import argparse, gzip, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
from time import perf_counter

HERE=Path(__file__).resolve().parent

def digest(b):
 return hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 p.add_argument('bundle',type=Path);p.add_argument('output',type=Path)
 p.add_argument('--cxx',default=os.environ.get('CXX','c++'))
 a=p.parse_args();bundle=a.bundle.resolve();out=a.output.resolve()
 out.mkdir(parents=True,exist_ok=False);t=perf_counter()
 meta=json.loads((bundle/'bundle.json').read_text())
 raw=gzip.decompress((bundle/'receipts.tsv.gz').read_bytes())
 if digest(raw)!=meta['receipts_sha256']:raise ValueError('receipt digest')
 if digest((bundle/'region/manifest.json').read_bytes())!=meta['region_manifest_sha256']:
  raise ValueError('region digest')
 times={};env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
 def run(label,cmd):
  t=perf_counter()
  with (out/(label+'.log')).open('w') as f:
   subprocess.run(list(map(str,cmd)),cwd=HERE,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
  times[label]=perf_counter()-t
 with tempfile.TemporaryDirectory(prefix='fto-region-') as tmp:
  tmp=Path(tmp);receipts=tmp/'receipts.tsv';receipts.write_bytes(raw)
  data=tmp/'inputs';exe=tmp/'ingest'
  run('export',[sys.executable,'-B','family_wave_region_ingest_inputs.py',
                bundle/'region',receipts,data])
  run('compile',[a.cxx,'-O3','-std=c++17','family_wave_region_ingest.cpp','-o',exe])
  hits=out/'hits.tsv';controls=out/'controls.tsv'
  run('scan',[exe,data,'bodies',hits])
  run('controls',[exe,data,'controls',controls])
  run('repeat',[exe,data,'bodies',out/'repeat.tsv'])
  if hits.read_bytes()!=(out/'repeat.tsv').read_bytes():raise ValueError('repeat differs')
  (out/'repeat.tsv').unlink()
  # Two disjoint 16-edge panels in the frozen manifest. Verify their union
  # against the whole-panel occurrence set, including source coordinates.
  bodies=(data/'bodies').read_bytes();split=4096
  if len(bodies)!=8192*36:raise ValueError('body layout')
  for label,part in [('panel-a',bodies[:split*36]),('panel-b',bodies[split*36:])]:
   (data/label).write_bytes(part)
   run(label,[exe,data,label,out/(label+'.tsv')])
  def tuples(path,offset=0):
   return {(int(row[0])+offset,*map(int,row[1:])) for line in path.read_text().splitlines()
           if (row:=line.split())}
  if tuples(hits)!=tuples(out/'panel-a.tsv')|tuples(out/'panel-b.tsv',split):
   raise ValueError('panel union mismatch')
  run('verify',[sys.executable,'-B','family_wave_region_ingest_verify.py',
                data,receipts,hits,controls,out/'verified.json'])
  run('exhaustive-control',[sys.executable,'-B','family_wave_region_ingest_control.py',
                            data,controls])
 result=dict(seconds=times,total_seconds=perf_counter()-t,repeat_new_keys=0,
             receipt_sha256=meta['receipts_sha256'],
             region_manifest_sha256=meta['region_manifest_sha256'],
             scope='CPU only; compile and independent exhaustive controls included in total.')
 (out/'timing.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
