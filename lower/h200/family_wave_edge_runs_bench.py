"""Reproduce the bounded edge-projection census and frozen-panel controls."""
import argparse,json,os,subprocess,sys,tempfile
from pathlib import Path
from time import perf_counter
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser()
 p.add_argument('output',type=Path);p.add_argument('--cxx',default=os.environ.get('CXX','c++'))
 a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False);start=perf_counter();times={}
 bodies=HERE/'results/family-wave/region-ingest-v1/region/bodies.tsv'
 def run(label,args):
  t=perf_counter()
  with (out/(label+'.log')).open('w') as f:
   subprocess.run(list(map(str,args)),cwd=HERE,stdout=f,stderr=subprocess.STDOUT,check=True,
                  env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
  times[label]=perf_counter()-t
 with tempfile.TemporaryDirectory(prefix='fto-edge-runs-') as tmp:
  tmp=Path(tmp);bm=tmp/'bitmaps';bm.mkdir();inp=tmp/'input';exe=tmp/'census';rev=tmp/'reverse'
  run('inputs',[sys.executable,'-B','family_wave_edge_runs_inputs.py',inp])
  run('compile-census',[a.cxx,'-O3','-std=c++17','family_wave_edge_runs.cpp','-o',exe])
  run('compile-reverse',[a.cxx,'-O3','-std=c++17','family_wave_edge_reverse.cpp','-o',rev])
  run('census',[exe,inp,6,bm])
  run('membership',[sys.executable,'-B','family_wave_edge_runs_test.py',inp,bm,'--samples',24])
  missing=tmp/'missing'
  run('missing',[sys.executable,'-B','family_wave_edge_runs_missing.py',bm,missing])
  (out/'representatives.tsv').write_bytes((missing/'representatives.tsv').read_bytes())
  run('lifts',[sys.executable,'-B','family_wave_edge_runs_lifts.py',
               missing/'representatives.tsv',out/'lifts.json'])
  run('panel',[sys.executable,'-B','family_wave_edge_runs_panel.py',bodies,
               '--engine',rev,'--output',out/'panel.json'])
 (out/'timing.json').write_text(json.dumps(dict(seconds=times,total=perf_counter()-start),
                                           indent=2)+'\n')
 print(json.dumps(times,indent=2))
if __name__=='__main__':main()
