"""Build the corrected target trial locally. Does not access Runpod."""
import argparse,hashlib,json,shutil,struct,subprocess,sys,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1<<20):h.update(b)
 return h.hexdigest()
def run(*args):subprocess.run(list(map(str,args)),check=True)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('targets',type=Path);p.add_argument('output',type=Path)
 a=p.parse_args()
 if a.output.exists():p.error('fresh output required')
 d=a.output.resolve();d.mkdir(parents=True)
 run(sys.executable,'-B',HERE/'prepare.py',a.targets.resolve(),d/'prepared','--count',64,'--prefixes',512)
 prep=d/'prepared'
 run('c++','-O3','-std=c++17',HERE/'edge_patterns.cpp','-o',d/'edge-build')
 run(d/'edge-build',prep/'tasks.bin',prep/'edge-patterns.bin')
 base=(prep/'tasks.bin').read_bytes();edge=(prep/'edge-patterns.bin').read_bytes()
 offset=16*60+256+11520+12*60+11520*16*2
 if len(edge)!=2*665280:raise ValueError('edge table size')
 (prep/'tasks-edge.bin').write_bytes(base[:offset]+edge+base[offset:])
 run('c++','-x','c++','-O3','-std=c++17',HERE/'search.cu','-o',d/'cpu-search')
 run(d/'cpu-search',prep/'tasks-edge.bin',prep/'oracle.bin',20000)
 run(sys.executable,'-B',HERE/'verify.py',prep/'tasks.json',prep/'oracle.bin',prep/'verified.json')
 payload=d/'payload';payload.mkdir()
 for n in ('search.cu','run.py'):shutil.copyfile(HERE/n,payload/n)
 shutil.copyfile(prep/'tasks-edge.bin',payload/'tasks.bin')
 manifest=dict(sha256={n:sha(payload/n) for n in ('search.cu','run.py','tasks.bin')},
               oracle_sha256=sha(prep/'oracle.bin'))
 (payload/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 with tarfile.open(d/'payload.tar.xz','w:xz') as tar:
  for f in sorted(payload.iterdir()):
   info=tarfile.TarInfo(f.name);info.size=f.stat().st_size;info.mode=0o644;info.mtime=0
   with f.open('rb') as stream:tar.addfile(info,stream)
 print(json.dumps(dict(manifest=manifest,archive_sha256=sha(d/'payload.tar.xz')),indent=2))
if __name__=='__main__':main()
