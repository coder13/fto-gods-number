from setup import *
import subprocess
def read(p):
    with open(p,'rb') as f:
        a=f.read(289); ret=[a]
        for s in range(2):
            n,=struct.unpack('<I',f.read(4))
            ret.append(sorted(f.read(7) for i in range(n)))
        assert f.read()==b''
        return ret
base=pathlib.Path('../family-here')
controls=0
for i,(name,t,b,w,s) in enumerate(jobs()):
    if len(w)>1:break
    fname=name+('x'+str(w[0]) if w else '')+'.bin'
    assert read(f'{i}.bin')==read(base/fname)
    controls+=1
print('Matching all tuple multisets including ties on',controls,'controls',flush=True)
ids=[i for i,j in enumerate(jobs()) if len(j[3])==2]
subprocess.run(['./join',*map(str,ids)],check=True)
