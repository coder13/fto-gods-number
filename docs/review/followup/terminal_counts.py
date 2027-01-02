"""Build and run the fixed-frame and all-goals terminal counts."""
from pathlib import Path
import tempfile,subprocess
base=Path(__file__).resolve().parent
model=(base.parent/'upper-here/model.txt').read_bytes()
with tempfile.TemporaryDirectory() as d:
 exe=Path(d)/'ends'
 subprocess.run(['c++','-std=c++17','-O3',str(base/'terminal_counts.cpp'),'-o',str(exe)],check=True)
 for frames in (1,12):
  out=subprocess.run([str(exe),str(frames)],input=model,stdout=subprocess.PIPE,check=True).stdout
  (base/f'terminal-{frames}.csv').write_bytes(out)
 out=subprocess.run([str(exe),'12','prices'],input=model,stdout=subprocess.PIPE,check=True).stdout
 (base/'terminal-prices-12.csv').write_bytes(out)
