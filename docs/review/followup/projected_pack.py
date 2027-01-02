"""Build the native projected-head pack without materializing individual orbit states."""
from pathlib import Path
import re,subprocess,tempfile,json,os
here=Path(__file__).resolve().parent
repo=Path(os.getenv('FTO_DIR',str(Path(__file__).resolve().parents[3])))
model=[bytes(map(int,l.split())) for l in (here.parent/'upper-here/model.txt').read_text().splitlines()]
moves=model[:16];frame=model[19];side=model[30]
other=sorted(set(range(36,60))-set(side))
sym=(repo/'lean/Fto/Symmetry.lean').read_text()
def table(name):
    chunk=sym.split('def '+name+' : Array Row := #[')[1].split('\n]')[0]
    return [(int(x,16).to_bytes(60,'little'),int(y,16).to_bytes(60,'little')) for x,y in re.findall(r'⟨(0x[0-9a-f]+),\s*(0x[0-9a-f]+)',chunk)]
p,c=[(bytes(s[r[i]] for i in range(60)),cc) for r,_ in table('rotations') for s,cc in table('relabelings')][565]
assert set(p[i] for i in side)==set(side)
z=model[619]
d={p[i]:c.index(j) for i,j in zip(side,z)}
want=[d[i] for i in side]
if __name__=='__main__':
    data=''.join(' '.join(map(str,row))+'\n' for row in moves+[frame,side,other,want,model[29]])
    with tempfile.TemporaryDirectory() as f:
        exe=Path(f)/'pack'
        subprocess.run(['c++','-std=c++17','-O3',str(here/'projected_pack.cpp'),'-o',str(exe)],check=True)
        with (here/'projected-pack.tsv').open('w') as out:
            subprocess.run([str(exe)],text=True,input=data,stdout=out,timeout=65,check=True)
