"""Lightweight network inputs for scan_rows.py --isolated.

The graph and finish catalogues are not needed in a worker process.
RowKernelBridge transfers these scans to BitDownhill given the same
rank rows and the same 21 physical networks as Trials.Primitives.
"""
from hashlib import sha256
from pathlib import Path
import subprocess as sp

NS = 'Fto.RowKernel'


def write(path,code):
    if not path.exists() or path.read_text()!=code:
        tmp=path.with_suffix('.tmp')
        tmp.write_text(code)
        tmp.replace(path)


def install(root,src,lib):
    expected = {k:h for h,k in (line.split() for line in
        Path('../upper/results/edge-route.sha256').read_text().splitlines())}
    def build(name,code):
        f = src/('Mini/'+name+'.lean')
        out = lib/('Mini/'+name+'.olean')
        stamp = out.with_suffix('.sha256')
        digest = sha256(code.encode()).hexdigest()
        if out.exists() and stamp.exists() and stamp.read_text()==digest:
            return
        write(f,code)
        temp = out.with_suffix('.building')
        sp.run(['lean','--root='+str(src),'-o',temp,f],check=True)
        temp.replace(out)
        stamp.write_text(digest)
    for directory in (src,lib):
        (directory/'Mini').mkdir(parents=True,exist_ok=True)
    imports = []
    choices = []
    for kind,letter,n,label,domain in [('gen','G',5,'frames','Gen'),('turn','T',16,'moves','Move')]:
        names = []
        for i in range(n):
            name = f'{letter}{i:02}'
            data = root/f'{kind}{i}.bin'
            assert sha256(data.read_bytes()).hexdigest()==expected[data.name]
            build(name,f'''import Fto.RowKernel
import Fto.RouteInput
namespace {NS}.Primitives
def {name} : Network := readEdgeNetwork "{data}"
end {NS}.Primitives
''')
            names.append(name)
            imports.append('import Mini.'+name)
        choices.append(f'def {label} (i : {domain}) : Network := [{", ".join(names)}].getD i.val []')
    build('Primitives','\n'.join(imports+[f'namespace {NS}.Primitives']+choices+[
        'def networks := combined moves frames',f'end {NS}.Primitives','']))
