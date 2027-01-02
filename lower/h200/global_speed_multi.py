"""CPU prototype for interleaving templates with a single suffix table."""
from collections import Counter
import argparse
from hashlib import sha256
import json
from pathlib import Path
import resource
import subprocess

from global_palette import source, change, slot_for_hit
from global_speed_edge import emit
from model import group_actions, play, solved, tables
from palette_ledger import PaletteLedger
from run import parse

HERE=Path(__file__).resolve().parent


def generate(edge):
    s=emit() if edge else source(True)
    s,sep,_=s.partition('int main(int argc,char** argv) try')
    if not sep:raise ValueError('main')
    if not edge:s='#ifdef __CUDACC__\n#error CPU-only experiment\n#endif\n'+s
    s=change(s,'if (!merge) std::cout<<"hit "<<f',
               'if (!merge) std::cout<<"hit "<<(U(n.path[11])>>4)<<\' \'<<f')
    return s+'\n#include "global_speed_multi.hpp"\n'


def templates(n):
    """Deterministic legal scrambles, one per distinct symmetry edge orbit."""
    import random
    rng=random.Random(20261231)
    group=group_actions()
    seen=set()
    out=[]
    candidates=['010ad96d']
    while len(out)<n:
        if candidates:word=candidates.pop()
        else:word=''.join(format(rng.randrange(16),'x') for _ in range(8))
        body=play(solved,parse(word))[24:]
        edge=body[:12]
        # p and c are full 60-site permutations, indexed in native labels.
        key=min(bytes(c[edge[p[i]-24]] for i in range(24,36)) for p,c in group)
        if key in seen:continue
        seen.add(key)
        out.append((word,PaletteLedger(body),key))
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path)
    p.add_argument('--depth',type=int,default=11)
    p.add_argument('--radius',type=int,default=6)
    p.add_argument('--templates',type=int,default=16)
    p.add_argument('--repeat',type=int,default=3)
    a=p.parse_args()
    if not(a.work.is_dir() and 1<=a.templates<=16 and 1<=a.repeat<=5 and
           0<a.radius<=6 and a.radius+2<a.depth<=13):
        p.error('bounded CPU settings required')
    resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
    roots=templates(a.templates)
    ledgers=[ledger for _,ledger,_ in roots]
    (a.work/'model').write_bytes(tables())
    (a.work/'roots').write_bytes(b''.join(bytes(c-24 for c in ledger.body(0)) for ledger in ledgers) +
                                  bytes((576-len(ledgers))*36))
    results={}
    expected=None
    verified={}
    for edge in (False,True):
        label='edge' if edge else 'baseline'
        cpp=a.work/(label+'.cpp');exe=a.work/label
        cpp.write_text(generate(edge))
        subprocess.run(['c++','-std=c++17','-O3','-march=native','-I',str(HERE),
                        str(cpp),'-o',str(exe)],check=True,stderr=subprocess.DEVNULL)
        out=a.work/'raw.out'
        with out.open('w') as f:
            r=subprocess.run([str(exe.resolve()),'model','roots',str(a.depth),
                str(a.radius),str(a.templates),str(a.repeat)],cwd=a.work,
                stdout=f,stderr=subprocess.PIPE,text=True,check=True)
        times={0:[],1:[]}
        for line in r.stderr.splitlines():
            if line.startswith('search '):
                _,mode,seconds=line.split()
                times[int(mode)].append(float(seconds))
            elif line.startswith('prepare '):prep=float(line.split()[1])
        groups=[]
        with out.open() as f:
            for line in f:
                parts=line.split()
                if parts[0]=='mode':groups.append((int(parts[1]),Counter(),Counter()))
                elif parts[0]=='hit':
                    tag,f,w=int(parts[1]),int(parts[2]),parts[3]
                    if not 0<=tag<len(ledgers):raise ValueError('bad tag')
                    hit=tag,f,w
                    if hit not in verified:
                        verified[hit]=slot_for_hit(ledgers[tag],f,parse(w),a.depth)
                    groups[-1][1][hit]+=1
                elif parts[0]=='done':
                    for d,count in enumerate(map(int,parts[3:])):groups[-1][2][d]+=count
                elif parts[0]!='begin':raise ValueError(line)
        if len(groups)!=2*a.repeat:raise ValueError('missing mode')
        filter_levels=None
        for mode,hits,levels in groups:
            if expected is None:expected=hits
            if hits!=expected:raise ValueError('tagged hit mismatch')
            if filter_levels is None:filter_levels=levels
            if levels!=filter_levels:raise ValueError('within-filter level mismatch')
        for mode in (0,1):
            if len(times[mode])!=a.repeat:raise ValueError('timing count')
            results[label+('_mixed' if mode else '_serial')]=dict(search=times[mode],
                setup=prep,hits=sum(hits.values()),
                digest=sha256(repr(sorted(hits.items())).encode()).hexdigest(),
                levels=dict(levels))
    print(json.dumps(dict(settings=vars(a)|{'work':str(a.work)},
        scrambles=[word for word,_,_ in roots],
        edge_orbit_sha256=[sha256(key).hexdigest() for _,_,key in roots],
        verified_unique_tagged_hits=len(verified),results=results),indent=2))


if __name__=='__main__':main()
