"""Compare the CPU edge gate with the unmodified shared search."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import resource
import subprocess
from time import perf_counter

from global_palette import source
from global_speed_edge import emit
from model import play, solved, tables
from palette_ledger import PaletteLedger
from run import parse

HERE=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path)
    p.add_argument('--depth',type=int,default=11)
    p.add_argument('--radius',type=int,default=6)
    p.add_argument('--repeat',type=int,default=30)
    p.add_argument('--scramble',default='010ad96d')
    a=p.parse_args()
    if not (a.work.is_dir() and 0<a.repeat<=500 and 0<a.radius<=6 and a.radius+2<a.depth<=16):
        p.error('existing work directory and bounded CPU settings required')
    # Limit each child process, including compilation.
    resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
    x=play(solved,parse(a.scramble))
    ledger=PaletteLedger(x[24:])
    (a.work/'model').write_bytes(tables())
    (a.work/'roots').write_bytes(b''.join(bytes(c-24 for c in ledger.body(k)) for k in range(576)))
    expected=None
    results={}
    for name,code in [('baseline',source(True,True)),('edge',emit(True))]:
        cpp=a.work/(name+'.cpp')
        exe=a.work/name
        cpp.write_text(code)
        subprocess.run(['c++','-std=c++17','-O3','-march=native','-Wno-stringop-overflow','-I',str(HERE),str(cpp),'-o',str(exe)],check=True)
        start=perf_counter()
        with (a.work/(name+'.out')).open('wb') as out:
            run=subprocess.run([str(exe.resolve()),str(a.depth),str(a.radius),'1','1',str(a.repeat)],
                               cwd=a.work,stdout=out,stderr=subprocess.PIPE,text=True,check=True)
        wall=perf_counter()-start
        groups=[]
        with (a.work/(name+'.out')).open() as stream:
            for line in stream:
                parts=line.split()
                if parts[0]=='body': groups.append((Counter(),Counter()))
                elif parts[0]=='hit':groups[-1][0][tuple(parts[1:])]+=1
                elif parts[0]=='done':
                    if int(parts[2])!=sum(groups[-1][0].values()):
                        raise RuntimeError('incomplete hits')
                    for d,count in enumerate(map(int,parts[3:])):groups[-1][1][d]+=count
                elif parts[0]!='begin':raise RuntimeError(line)
        if len(groups)!=a.repeat:raise RuntimeError('missing passes')
        if expected is None:expected=[g[0] for g in groups]
        elif [g[0] for g in groups]!=expected:raise RuntimeError('raw hit multiset differs')
        digest=sha256(repr(sorted(groups[0][0].items())).encode()).hexdigest()
        times=[float(line.split()[1]) for line in run.stderr.splitlines() if line.startswith('search ')]
        prep=[float(line.split()[1]) for line in run.stderr.splitlines() if line.startswith('prepare ')]
        if len(times)!=a.repeat or len(prep)!=1:raise RuntimeError(run.stderr)
        results[name]=dict(wall=wall,setup=prep[0],search=times,sha256=digest,
                           hits=sum(sum(g[0].values()) for g in groups),
                           levels=dict(groups[0][1]))
    print(json.dumps(dict(settings=vars(a)|{'work':str(a.work)},results=results),indent=2))


if __name__=='__main__':main()
