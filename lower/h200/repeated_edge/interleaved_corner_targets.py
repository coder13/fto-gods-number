"""Probe k1 + short body scramble + k2, with two nine-turn corner loops."""
import argparse,gzip,hashlib,json,struct,subprocess,sys,tempfile,time
from pathlib import Path
START=time.perf_counter()
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import allow,corner_tree,group_actions,identity,moves,play,solved,step,undo
from extend23 import check,inverse
from inverse_six_test import conjugate

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('factors','indexed','body','output'):p.add_argument(name,type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    corners=sorted(corner_tree())
    gaps=[bytes.fromhex(s.split()[0]) for s in (ROOT/'results/global-return-gaps.tsv').read_text().splitlines()]
    with gzip.open(a.indexed,'rt') as f:
        targets=[(f'index:{r}:{c}',corners[int(c)]+gaps[int(r)]) for r,c in (l.split() for l in f)]
    targets.extend((f'body6576:{i}',bytes.fromhex(x)) for i,x in
                   (l.split() for l in a.body.read_text().splitlines()))
    real=len(targets)
    atoms=[tuple(int(c,16) for c in s) for s in
           (ROOT.parents[1]/'upper/construct23/corner-loops/loops.tsv').read_text().splitlines()]
    if len(atoms)!=16 or any(len(w)!=9 for w in atoms):raise ValueError('atoms')
    perms=[play(identity,undo(w)) for w in [()]+atoms]
    if any(play(solved,w)[24:]!=solved[24:] for w in atoms):raise ValueError('body-preserving atoms')
    raw=a.factors.read_bytes();off=576*120
    nk=struct.unpack_from('<I',raw,off)[0];off+=4
    keys=[raw[off+24*i:off+24*(i+1)] for i in range(nk)];off+=24*nk
    nb=struct.unpack_from('<I',raw,off)[0];off+=4
    if (nk,nb)!=(225,485857):raise ValueError('factor layout')
    def body(i):return raw[off+60*i:off+60*i+36]
    group=group_actions()
    for i in range(12):
        u=tuple((i+j)%16 for j in range(i%6))
        x=play(solved,atoms[i]+u+atoms[(i+3)%16])
        p,c=group[(31*i+1)%576]
        targets.append((f'control:{i}',step(inverse(c),step(x,inverse(p)))))
    prepared=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'interleaved_corner_probe.cpp'),
                        '-o',str(d/'probe')],check=True)
        (d/'targets').write_bytes(b''.join(x for _,x in targets))
        (d/'loops').write_bytes(struct.pack('<I',len(perms))+b''.join(perms))
        subprocess.run([d/'probe',a.factors,d/'targets',d/'loops',d/'matches'],
                       check=True,capture_output=True)
        matches=list(struct.iter_unpack('<IIII',(d/'matches').read_bytes()))
    projected=time.perf_counter()
    wanted={body(b) for _,_,_,b in matches}
    routes={b:[] for b in wanted}
    def visit(perm,w):
        b=bytes(solved[i] for i in perm[24:])
        if b in routes:routes[b].append((w,perm[:24]))
        if len(w)==5:return
        for m in range(16):
            if not w or allow[16*w[-1]+m]:visit(step(perm,moves[m]),w+(m,))
    visit(identity,())
    enumerated=time.perf_counter()
    first={play(solved,w)[:24]:w for w in [()]+atoms}
    hits={};tests=0
    for t,g,l,b in matches:
        name,x=targets[t];p,c=group[g]
        y=step(c,step(x,p));z=play(y,undo(([()]+atoms)[l]))
        if z[24:]!=body(b):raise ValueError('transport')
        for u,up in routes[body(b)]:
            tests+=1
            corner=bytearray(24)
            for j,k in enumerate(up):corner[k]=z[j]
            k1=first.get(bytes(corner))
            if k1 is None:continue
            k2=([()]+atoms)[l]
            turns=conjugate(p);back=[turns.index(m) for m in range(16)]
            answer=tuple(back[m] for m in undo(k2)+undo(u)+undo(k1))
            if len(answer)>23:raise ValueError('budget')
            check(x,answer)
            if name not in hits or len(answer)<len(hits[name]):hits[name]=answer
    controls=[name for name,_ in targets[real:]]
    if any(name not in hits for name in controls):raise ValueError('positive control failed')
    hits={n:w for n,w in hits.items() if not n.startswith('control:')}
    realmatches=[row for row in matches if row[0]<real]
    report=dict(scope='Two recorded nine-turn corner loops around an arbitrary normalized <=5-turn body scramble. '
                      'Each new witness is checked in both models. Other partial ledgers not reconciled.',
                targets=real,positive_controls=len(controls),
                body_projection_targets=len({t for t,_,_,_ in realmatches}),
                body_alignments=len(realmatches),distinct_matching_bodies=len({b for _,_,_,b in realmatches}),
                corner_tests_including_controls=tests,dual_verified_new=len(hits),
                witnesses={n:''.join(f'{m:x}' for m in w) for n,w in hits.items()},
                seconds=dict(prepare=prepared-START,projection=projected-prepared,
                             routes=enumerated-projected,verify=time.perf_counter()-enumerated,
                             total=time.perf_counter()-START))
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
