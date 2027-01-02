"""Test only the new target coverage of the frozen 1/64 multi-witness fibre sample."""
import argparse,gzip,json,mmap,random,struct,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import corner_tree,group_actions,moves,play,solved,step,undo
from extend23 import check,inverse
from inverse_six_test import conjugate
from family_wave_mixed_incidence_verify import AS,BS
from global_checker_center_kernel import word
from global_checker_index_trace_next import reduce_prefix
from fibre_targets import sha,rank10,decode10,centre_key,unpack

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('factors','indexed','body','distance','a_costs','fibre','sample','output'):
        ap.add_argument(k,type=Path)
    ap.add_argument("--trace",action="store_true")
    a=ap.parse_args()
    if a.output.exists():ap.error('fresh output required')
    start=time.perf_counter()
    corners=json.loads(gzip.decompress((ROOT/'results/nested-factors-v1/banks-ab.json.gz').read_bytes()))['corner']
    ks=[tuple(int(c,16) for c in r['scramble']) for r in corners]
    cs=[bytes.fromhex(r['state'])[:24] for r in corners]
    if len(ks)!=225 or any(play(solved,k)!=c+solved[24:] for c,k in zip(cs,ks)):
        raise ValueError('corner bank')
    ci=sorted(corner_tree())
    gaps=[bytes.fromhex(s.split()[0]) for s in (ROOT/'results/global-return-gaps.tsv').read_text().splitlines()]
    with gzip.open(a.indexed,'rt') as f:
        targets=[(f'index:{r}:{c}',ci[int(c)]+gaps[int(r)]) for r,c in (l.split() for l in f)]
    targets += [(f'body6576:{i}',bytes.fromhex(x)) for i,x in (l.split() for l in a.body.read_text().splitlines())]
    real=len(targets);group=group_actions()
    tr=[]
    for m in moves:
        p=[j-24 for j in m[24:36]];tr.append([p.index(i) for i in range(12)])
    df=a.distance.open('rb');dm=mmap.mmap(df.fileno(),0,access=mmap.ACCESS_READ)
    if len(dm)!=239500800:raise ValueError('distance table')
    def edge_word(x):
        p=[v-24 for v in x[24:36]];e=[p.index(i) for i in range(12)][:10]
        r=rank10(e);path=[]
        while dm[r]:
            for m in range(16):
                t=rank10([tr[m][i] for i in e])
                if dm[t]+1==dm[r]:
                    path.append(m);r=t;e=decode10(r);break
            else:raise ValueError('edge descent')
        return tuple(undo(path))
    rng=random.Random(641323)
    with a.sample.open('rb') as f:
        size=a.sample.stat().st_size
        if size!=2014080*18:raise ValueError('sample size')
        for j in range(32):
            f.seek(18*rng.randrange(size//18))
            key,bu,bv,du,dv=struct.unpack('<QIIBB',f.read(18))
            v=tuple(word(bu,du)+undo(word(bv,dv)))
            if centre_key(play(solved,v))!=key:raise ValueError('sample provenance')
            seed=tuple(rng.randrange(16) for _ in range(j%4))
            u=edge_word(play(solved,seed));k=ks[1+j%16] if j%2 else ()
            if len(k+v+u)>23:k=()
            if len(k+v+u)>23:raise ValueError('control budget')
            x=play(solved,k+v+u)
            if edge_word(x)!=u:raise ValueError('control edge')
            targets.append((f'control:{j}',x))
    prep=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='fto-fibre-multi-') as tmp:
        d=Path(tmp)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'fibre_multi_target.cpp'),'-o',str(d/'probe')],check=True)
        with (d/'meta').open('wb') as f:
            f.write(solved+b''.join(moves)+bytes(AS+BS)+struct.pack('<I',len(ks)))
            for c,k in zip(cs,ks):f.write(c+bytes([len(k)]))
        (d/'targets').write_bytes(b''.join(x for _,x in targets))
        cmd=[d/'probe',a.factors,d/'meta',a.distance,a.a_costs,a.fibre,
             a.sample,d/'targets',d/'hits',str(real)]
        if a.trace:cmd.append('trace')
        run=subprocess.run(cmd,check=True,capture_output=True,text=True)
        data=(d/'hits').read_bytes()
    scanned=time.perf_counter()
    fmt=struct.Struct('<IIIQBQBBIIBB')
    if len(data)%fmt.size:raise ValueError('record size')
    best={}
    for t,g,ci0,u,lu,key,cost,hasb,bu,bv,du,dv in fmt.iter_unpack(data):
        name,x=targets[t];p,c=group[g]
        k=ks[ci0];v=tuple(word(bu,du)+undo(word(bv,dv)));u=unpack(u,lu)
        if not hasb or len(v)!=cost or centre_key(play(solved,v))!=key:
            raise ValueError('middle provenance')
        y=step(c,step(x,p))
        if play(solved,k+v+u)!=y:raise ValueError('product alignment')
        turn=conjugate(p);back=[turn.index(m) for m in range(16)]
        raw=k+v+u
        reduced=reduce_prefix(raw) if a.trace else raw
        if len(reduced)>23:continue
        answer=tuple(back[m] for m in undo(reduced))
        if t not in best or (len(answer),answer)<(len(best[t]),best[t]):best[t]=answer
    for t,w in best.items():check(targets[t][1],w)
    controls=sum(t>=real for t in best)
    if controls!=32:raise ValueError(f'controls {controls}')
    hits={targets[t][0]:''.join(f'{m:x}' for m in w) for t,w in best.items() if t<real}
    r=dict(scope='1/64 selected multi-witness B fibre vs full A + single B raw-budget baseline, '
                 'with deterministic edge descent and 225 corner loops, across 576 frames. '
                 'Fresh means outside this baseline only.',
           inputs={str(p):sha(p) for p in (a.factors,a.indexed,a.body,a.distance,a.a_costs,a.fibre,a.sample,
                   ROOT/'results/global-return-gaps.tsv',ROOT/'results/nested-factors-v1/banks-ab.json.gz')},
           trace_reduction=a.trace,baseline_budget='raw length only',
           targets=real,controls=controls,native=run.stderr.strip(),transporter_rows=len(data)//fmt.size,
           dual_verified_new=len(hits),witnesses=hits,
           seconds=dict(prepare=prep-start,compile_scan=scanned-prep,replay=time.perf_counter()-scanned,
                        total=time.perf_counter()-start))
    a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
