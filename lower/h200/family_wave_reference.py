"""Differential against every compatible template with ordinary palette filters."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from family_wave_join import key,projection
from global_palette import source
from model import frames, play, require, solved, tables, undo
from palette_ledger import PALETTES, SITES
from run import parse,ways


def partitions(sites):
    if not sites:
        yield ()
        return
    for pair in combinations(sites[1:],2):
        left=tuple(i for i in sites[1:] if i not in pair)
        for tail in partitions(left):
            yield ((sites[0],*pair),*tail)


def generate(x,side):
    templates=[]
    controls=[]
    for p in partitions(SITES[1-side]):
        t=bytearray(x)
        for colour,triple in zip(PALETTES[1-side],p,strict=True):
            for i in triple:t[36+i]=colour
        templates.append(bytes(c-24 for c in t[24:]))
        controls.append(key(t,side))
    require(len(templates)==len(set(controls))==15400,'partitions')
    return b''.join(templates),controls


def benchmark(folder,scramble,side,d,r):
    x=play(solved,parse(scramble))
    roots,keys=generate(x,side)
    base=key(x,side)
    with TemporaryDirectory(dir=folder) as name:
        loc=Path(name)
        (loc/'roots').write_bytes(roots)
        (loc/'model').write_bytes(tables())
        (loc/'check').write_bytes(projection())
        cpp=loc/'serial.cpp'
        cpp.write_text(source(True,True).replace('global_palette.hpp','family_wave_reference.hpp'))
        subprocess.run(['c++','-std=c++17','-O3','-I',str(Path(__file__).parent),
                        str(cpp),'-o',str(loc/'serial')],check=True)
        serial=subprocess.check_output([loc/'serial',loc/'model',loc/'roots',str(d),str(r)],text=True)
        it=iter(serial.splitlines())
        setup=next(it).split()
        require(setup[0]=='setup','setup')
        old=Counter()
        for i,expected in enumerate(keys):
            require(next(it)==f'template {i}' and next(it)=='begin 0 0 208 208','reference')
            count=0
            for line in it:
                tag,*v=line.split()
                if tag=='done':
                    require(v[:2]==['0',str(count)] and len(v)==2+d-2,'reference counters')
                    break
                require(tag=='hit' and len(v)==2,'reference hit')
                f,w=v
                require(key(play(frames[int(f)],undo(parse(w))),side)==expected,'wrong template')
                old[f,w]+=1
                count+=1
            else:raise ValueError('truncated')
        elapsed=next(it).split()
        require(elapsed[0]=='seconds' and next(it,None) is None,'reference finish')
        new=subprocess.check_output([folder/'join',loc/'model',str(d),str(r),str(side)],
                                    text=True,input=base+'\n')
        report=subprocess.check_output([folder/'checker',loc/'check',str(side),str(d)],
                                      text=True,input=new).splitlines()
        ix=report[0].split()
        done=report[-1].split()
        require(ix[:2]==['index',str(sum(ways(-1,i) for i in range(r+1)))] and
                done[:3]==['done',base,str(ways(-1,d-r))],'join counters')
        actual=Counter(tuple(line.split()[1:]) for line in new.splitlines() if line.startswith('hit '))
        require(old==actual and sum(old.values())==int(done[4])>0,'different path multisets')
        return dict(depth=d,radius=r,scramble=scramble,side=side,templates=len(keys),
                    old_setup=float(setup[1]),new_setup=float(ix[2]),
                    old_scan=float(elapsed[1]),new_scan=float(done[5]),
                    hits=int(done[4]),patterns=int(done[6]),bodies=int(done[7]),states=int(done[8]),
                    sha256=sha256(repr(sorted(actual.items())).encode()).hexdigest())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('--depth',type=int,default=9)
    p.add_argument('--radius',type=int,default=6)
    p.add_argument('--scramble',default='010ad96d')
    p.add_argument('--side',type=int,choices=(0,1),default=0)
    a=p.parse_args()
    print(json.dumps(benchmark(a.directory.resolve(),a.scramble,a.side,a.depth,a.radius),indent=2))
