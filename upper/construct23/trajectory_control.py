"""Planted full-state controls for the native trajectory join."""
import argparse,gzip,json,struct,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE/'body_pilot'),str(ROOT/'lower/h200')]
from model import identity,moves,step,play,undo,allow,corner_tree
from wave_neighbor_cover import bundles
p=argparse.ArgumentParser()
p.add_argument('--native',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
folder=bundles(282)[0]
row,rec=next(iter(json.loads((folder/'manifest.json').read_text()).items()))
lines=gzip.decompress((folder/f'{row}.txt.gz').read_bytes()).decode().splitlines()
body=bytes.fromhex(rec['body']);corners=sorted(corner_tree())
i=next(i for i,w in enumerate(lines[1:]) if w!='-' and len(w)>=6)
w=tuple(int(c,16) for c in lines[i+1]);j=5
mid=play(corners[i]+body,w[:j]);prefix=(0,1,2)
assert len(prefix)+len(w)-j<=23
targets=[mid,play(mid,undo(prefix))]
paths=[]
def visit(s,w):
    paths.append((w,s))
    if len(w)<3:
        for m in range(16):
            if not w or allow[16*w[-1]+m]:visit(step(s,moves[m]),w+(m,))
visit(identity,())
pi=next(k for k,(w,p) in enumerate(paths) if w==prefix)
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    (d/'model').write_bytes(b''.join(moves)+struct.pack('<I',len(paths))+
                            b''.join(bytes([len(w)])+p for w,p in paths))
    (d/'targets').write_bytes(struct.pack('<I',2)+b''.join(targets))
    (d/'corners').write_bytes(b''.join(corners))
    with (d/'sources').open('wb') as f:
        f.write(struct.pack('<I',1)+body)
        for raw in lines[1:]:
            w=tuple(int(c,16) for c in raw) if raw!='-' else ()
            f.write(bytes([len(w)])+bytes(w)+bytes(23-len(w)))
    q=subprocess.run([str(a.native),*(str(d/n) for n in
        ('model','targets','sources','corners','matches'))],check=True,capture_output=True,text=True)
    hits=set(struct.iter_unpack('<IIIII',(d/'matches').read_bytes()))
    assert (0,i,j,0,0) in hits and (0,i,j,1,pi) in hits
r=dict(controls=2,passed=True,native=q.stderr.strip(),
       scope='Planted exact intermediate and three-turn prefix matches, with charged suffix lengths.')
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
