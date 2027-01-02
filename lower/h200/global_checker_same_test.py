"""Check same-class counts, with optional full native reproductions."""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from global_checker_cells import HIST, ROOT, TOTAL, CORNERS
from global_checker_limits import CENTRES
from global_checker_route import A, B_SITES, factor
from global_checker_same import size
from model import moves, rotations, solved, require, step

MODEL = solved+b''.join(moves+rotations)
GROUPS = {1:2832,3:576,9:160,81:16}
META = ROOT/'global-checker-same.json'


def geometry():
    limits = json.loads((ROOT/'global-checker-limits.json').read_text())
    require({int(k):v for k,v in limits['geometry']['classes_by_stabilizer'].items()}==GROUPS,
            'edge class counts')
    h,_ = factor(A,set(range(24))|set(B_SITES))
    def restrict(p):
        return bytes(B_SITES.index(p[i]) for i in B_SITES)
    actions = {p[:24]:restrict(p) for p in h}
    require(all(actions[p[:24]]==restrict(p) for p in rotations),'frame action')
    first = bytes(i//3 for i in range(12))
    centre = [p for p in actions.values() if all(step(p,restrict(moves[i]))==
              step(restrict(moves[i]),p) for i in A)]
    require(len(centre)==2,'centre order')
    z, = [p for p in centre if p[0]!=0]
    require(all(i!=v and z[v]==i for i,v in enumerate(z)) and
            step(first,z)==bytes(map(int,'321230103012')),'opposite pairs')
    require(sum(GROUPS.values())*CENTRES==1324646400 and
            sum(n*81**2//t for t,n in GROUPS.items())*CENTRES**2*CORNERS==TOTAL,
            'orientation count')
    require(json.loads(json.dumps(size()))==json.loads(META.read_text()),'Burnside census')
    print('checked both orbit counts and central involution',flush=True)


def reports(depth):
    return (ROOT/f'global-checker-same{depth}.txt',ROOT/f'global-checker-same-probes{depth}.txt')


def audit(depth):
    scan,sparse = [p.read_text().splitlines() for p in reports(depth)]
    for data in (scan,sparse):
        require(data[:2]==['group '+str(i)+' '+' '.join(map(str,HIST)) for i in range(2)],
                'outer distances')
    require(len(scan)==28 and len(sparse)==depth+13,'incomplete input')
    require(scan[2:7]==['width 21650 1 11016 11454 226566854',
                        'degree 31192 51 621 648 18992910',
                        'memory 84521600 479001600 33554432',
                        'reverse 20212416 complete 31192',
                        'partitions 960 stabilizer permutations 368961'],'template census')
    require(scan[7]==f'physical {(depth-1)*4} per_case 11520','physical controls')
    def read(line,tag):
        fields = line.split()
        require(fields[0]==tag,'missing '+tag)
        return list(map(int,fields[1:]))
    d,all_paths,distinct,keys = read(scan[9],'scan')
    n,single,wide,rare_hits,full = read(scan[10],'rows')
    busiest,widest = read(scan[11],'max')
    require(d==depth and full==0 and widest<CENTRES and
            single<=n<=distinct<=all_paths and keys<=distinct*11454 and wide<=n,
            'unrestricted support')
    last = wide
    probes = []
    for line in scan[12:]:
        tag,j,k,count,name = line.split()
        require(tag=='probe' and 0<=int(count)<=last,'filter chain')
        probes.append((int(k),int(j),name))
        last = int(count)
    require(last==0 and probes==sorted(probes),'column order')
    for i,line in enumerate(sparse[2:7]):
        tag,j,name,k,volume = line.split()
        require(tag=='target' and int(j)==i and name==probes[i][2] and
                int(k)==probes[i][0] and int(volume)<=11520*int(k),'column inversion')
    expect=[1,8,48,576]
    while len(expect)<=depth:
        expect.append(12*(expect[-1]+expect[-2]))
    for i,line in enumerate(sparse[7:8+depth]):
        level,m,*tested = read(line,'depth')
        require(level==i and m==expect[i] and len(tested)==5 and max(tested)<=m,'middle count')
    require(sparse[-5].startswith('checks '),'missing projection checks')
    hits={}
    for line in sparse[-4:]:
        t,*vals = read(line,'mask')
        require(t in GROUPS and t not in hits and len(vals)==31 and min(vals)>=0
                and sum(vals)<=GROUPS[t]*CENTRES,'mask report')
        hits[t]=[GROUPS[t]*CENTRES-sum(vals)]+vals
    def count(t,mask):
        return sum(v for i,v in enumerate(hits[t]) if i&mask==mask)
    require(count(1,1)==rare_hits,'independent solved probe census')
    all_masks = [sum(count(t,i) for t in GROUPS) for i in range(32)]
    minimal = min((m.bit_count(),m) for m in range(1,32) if not all_masks[m])
    require(all_masks[0]==1324646400 and all_masks[19]==0,'three target obstruction')
    require(minimal[0]==depth-5,'smaller subset')
    opposite = sum(count(t,2)*81**2*CORNERS//t for t in GROUPS)
    if depth==8:
        src=(ROOT.parents[2]/'lean/Fto/Lower/GlobalCheckerSame.lean').read_text()
        for t,vals in hits.items():
            require(f"({t},[{','.join(map(str,vals[1:]))}])" in src,'Lean masks')
        require(f'hits 2 = {all_masks[2]}' in src and f'positions 2 = {opposite}' in src,
                'Lean totals')
    print(depth,'normal middles',sum(expect),'intersection',all_masks[19],
          'minimal',minimal,'opposite rows',all_masks[2],
          'opposite positions',opposite,'of',TOTAL//CENTRES,flush=True)


def reproduce(full,direct):
    with TemporaryDirectory() as tmp:
        for i,tag in enumerate(['scan','probes']):
            if not full and i==0:
                continue
            path = Path(tmp)/tag
            run([os.environ.get('CXX','c++'),'-std=c++17','-O3','-march=native',
                 str(ROOT.parent/f'global_checker_same_{tag}.cpp'),'-o',str(path)],check=True)
            for d in ([7,8] if full else [7]):
                for extra in ([[],['--audit']] if direct and i==0 else [[]]):
                    r = run([str(path),str(d),*extra],input=MODEL,stdout=-1,check=True)
                    require(r.stdout==reports(d)[i].read_bytes(),'native mismatch')
                    print('matched',tag,d,*extra,flush=True)


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--full',action='store_true',help='rebuild the full matrix and depth-eight scans')
    p.add_argument('--direct',action='store_true',help='repeat --full scans without leading-turn symmetry')
    args = p.parse_args()
    geometry()
    for d in (7,8):
        audit(d)
    reproduce(args.full,args.direct)
