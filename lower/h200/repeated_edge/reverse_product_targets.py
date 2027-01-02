"""Test the reversed ordered product of a short route and body-preserving loops."""
import argparse,gzip,hashlib,json,struct,subprocess,sys,tempfile,time
from pathlib import Path
START=time.perf_counter()
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import allow,corner_tree,group_actions,identity,moves,play,solved,step,undo
from extend23 import check,inverse
from inverse_six_test import conjugate

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('factors','indexed','body','loops','output'):p.add_argument(name,type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    corners=sorted(corner_tree())
    gaps=[bytes.fromhex(s.split()[0]) for s in (ROOT/'results/global-return-gaps.tsv').read_text().splitlines()]
    with gzip.open(a.indexed,'rt') as f:
        targets=[(f'index:{r}:{c}',corners[int(c)]+gaps[int(r)])
                 for r,c in (line.split() for line in f)]
    targets += [(f'body6576:{i}',bytes.fromhex(x)) for i,x in
                (line.split() for line in a.body.read_text().splitlines())]
    real=len(targets)
    loops=[tuple(int(c,16) for c in s) for s in a.loops.read_text().splitlines()]
    perms=[]
    for k in loops:
        q=play(identity,k)
        if play(solved,k)[24:]!=solved[24:] or q[24:36]!=identity[24:36] or len(k)>23:
            raise ValueError('loop does not fix edge sites or body colours')
        perms.append(q)
    group=group_actions()
    short=[k for k in loops if len(k)<=18]
    for i in range(16):
        k=short[(i*37)%len(short)];w=tuple((i+j)%16 for j in range(i%6))
        x=play(solved,undo(w)+undo(k))
        targets.append((f'control:{i}',x))
        p,c=group[(31*i+1)%len(group)]
        targets.append((f'control-transformed:{i}',step(inverse(c),step(x,inverse(p)))))
    prep=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'reverse_product_probe.cpp'),
                        '-o',str(d/'probe')],check=True)
        (d/'table').write_bytes(solved+b''.join(moves)+allow+struct.pack('<I',len(loops))+
                               b''.join(q+bytes([len(k)]) for q,k in zip(perms,loops)))
        (d/'targets').write_bytes(b''.join(x for _,x in targets))
        run=subprocess.run([d/'probe',a.factors,d/'table',d/'targets',d/'matches'],
                           check=True,capture_output=True,text=True)
        matches=list(struct.iter_unpack('<IIII',(d/'matches').read_bytes()))
    scanned=time.perf_counter()
    hits={}
    for t,g,k,code in matches:
        name,x=targets[t];p,c=group[g]
        length=code>>20
        if length>5:raise ValueError('route length')
        w=tuple((code>>(4*j))&15 for j in range(length))
        y=step(c,step(x,p))
        if play(solved,undo(w)+undo(loops[k]))!=y:raise ValueError('product alignment')
        turns=conjugate(p);back=[turns.index(m) for m in range(16)]
        answer=tuple(back[m] for m in loops[k]+w)
        check(x,answer)
        if name not in hits or (len(answer),answer)<(len(hits[name]),hits[name]):hits[name]=answer
    if any(n not in hits for n,_ in targets[real:]):raise ValueError('missing control')
    hits={n:w for n,w in hits.items() if not n.startswith('control')}
    r=dict(scope='Selected reversed product: solved * inverse(short route) * inverse(loop). '
                 'Exact full-colour matching in all 576 frames; positive-only scoped results.',
           inputs={str(k):sha(v) for k,v in [('factors',a.factors),('indexed',a.indexed),
                   ('body',a.body),('loops',a.loops),('gap_index',ROOT/'results/global-return-gaps.tsv')]},
           targets=real,loops=len(loops),controls=len(targets)-real,
           matches=len(matches),dual_verified_new=len(hits),native=run.stderr.strip(),
           seconds=dict(prepare=prep-START,compile_scan=scanned-prep,
                        replay=time.perf_counter()-scanned,total=time.perf_counter()-START),
           witnesses={n:''.join(f'{m:x}' for m in w) for n,w in hits.items()})
    with a.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
