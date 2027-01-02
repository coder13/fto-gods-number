"""Replay selected edge-fibre product membership on frozen residuals."""
import argparse,gzip,hashlib,json,mmap,random,struct,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import corner_tree,group_actions,identity,moves,play,solved,step,undo
from extend23 import check,inverse
from inverse_six_test import conjugate
from family_wave_mixed_incidence_verify import AS,BS
from global_checker_center_kernel import word
from global_checker_index_trace_next import reduce_prefix

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(1<<20):h.update(b)
    return h.hexdigest()

def rank10(e):
    used=r=0
    for i,x in enumerate(e):
        r=r*(12-i)+x-(used&((1<<x)-1)).bit_count();used|=1<<x
    return r

def decode10(r):
    digits=[0]*10
    for i in range(9,-1,-1):digits[i],r=r%(12-i),r//(12-i)
    left=list(range(12));return [left.pop(d) for d in digits]

def centre_key(x):
    return sum(sorted({solved[i] for i in p}).index(x[i])<<(2*(12*j+k))
               for j,p in enumerate((AS,BS)) for k,i in enumerate(p))

def unpack(n,d):return tuple((n>>(4*i))&15 for i in range(d))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('factors','indexed','body','distance','union','fibre','output'):
        ap.add_argument(k,type=Path)
    ap.add_argument('--trace',action='store_true',help='allow trace reductions across factor boundaries')
    a=ap.parse_args()
    if a.output.exists():ap.error('fresh output required')
    start=time.perf_counter()
    corners=json.loads(gzip.decompress((ROOT/'results/nested-factors-v1/banks-ab.json.gz').read_bytes()))['corner']
    ks=[tuple(int(c,16) for c in x['scramble']) for x in corners]
    cs=[bytes.fromhex(x['state'])[:24] for x in corners]
    if len(ks)!=225 or any(play(solved,w)!=c+solved[24:] for c,w in zip(cs,ks)):
        raise ValueError('corner bank')
    corners_idx=sorted(corner_tree())
    gaps=[bytes.fromhex(s.split()[0]) for s in (ROOT/'results/global-return-gaps.tsv').read_text().splitlines()]
    with gzip.open(a.indexed,'rt') as f:
        targets=[(f'index:{r}:{c}',corners_idx[int(c)]+gaps[int(r)]) for r,c in (l.split() for l in f)]
    targets += [(f'body6576:{i}',bytes.fromhex(x)) for i,x in (l.split() for l in a.body.read_text().splitlines())]
    real=len(targets);group=group_actions()
    # Fixed-size sorted union supports exact binary lookup for planted controls.
    uf=a.union.open('rb');um=mmap.mmap(uf.fileno(),0,access=mmap.ACCESS_READ)
    def union_cost(key):
        lo,hi=0,len(um)//9
        while lo<hi:
            mid=(lo+hi)//2;k=struct.unpack_from('<Q',um,9*mid)[0]
            if k<key:lo=mid+1
            else:hi=mid
        if 9*lo>=len(um) or struct.unpack_from('<Q',um,9*lo)[0]!=key:return None
        return um[9*lo+8]
    tr=[]
    for m in moves:
        p=[j-24 for j in m[24:36]];tr.append([p.index(i) for i in range(12)])
    df=a.distance.open('rb');dm=mmap.mmap(df.fileno(),0,access=mmap.ACCESS_READ)
    if len(dm)!=239500800 or len(um)!=9*16251671:raise ValueError('table lengths')
    def edge_word(x):
        p=[v-24 for v in x[24:36]];inv=[p.index(i) for i in range(12)]
        e=inv[:10];r=rank10(e);path=[]
        while dm[r]:
            for m in range(16):
                nxt=[tr[m][i] for i in e];t=rank10(nxt)
                if dm[t]+1==dm[r]:
                    path.append(m);r=t;e=decode10(r);break
            else:raise ValueError('edge descent')
        return tuple(undo(path))
    rng=random.Random(231710)
    # Gather control candidates from both selected middle sources. B wins
    # equal-cost ties, exactly as in the native probe.
    b_controls=[]
    with a.fibre.open('rb') as f:
        size=a.fibre.stat().st_size
        if size%18:raise ValueError('fibre length')
        for _ in range(10000):
            if len(b_controls)>=16:break
            f.seek(18*rng.randrange(size//18));key,u,v,du,dv=struct.unpack('<QIIBB',f.read(18))
            if du+dv<=9 and union_cost(key)==du+dv:
                b_controls.append((word(u,du)+undo(word(v,dv)),du+dv,'B'))
    source=json.loads(gzip.decompress((ROOT/'results/nested-factors-v1/banks-ab.json.gz').read_bytes()))
    a_controls=[]
    candidates=source['center'];rng.shuffle(candidates)
    # Reject A candidates if B wins the selected tie or a cheaper path exists.
    wanted={}
    for row in candidates[:128]:
        w=tuple(int(c,16) for c in row['scramble']);x=play(solved,w);key=centre_key(x)
        wanted[key]=(w,union_cost(key))
    b_keys=set()
    with a.fibre.open('rb') as f:
        while b:=f.read(18):
            key,_,_,du,dv=struct.unpack('<QIIBB',b)
            if key in wanted and du+dv==wanted[key][1]:b_keys.add(key)
    for key,(w,cost) in wanted.items():
        if key not in b_keys and cost is not None and cost<=len(w) and cost<=12:
            a_controls.append((w,cost,'A'))
            if len(a_controls)==16:break
    if len(b_controls)!=16 or len(a_controls)!=16:raise ValueError('control selection')
    control_middles={}
    for j,(v,cost,kind) in enumerate(a_controls+b_controls):
        k=ks[1+(j*37)%16] if j%2 else ()
        seed=tuple(rng.randrange(16) for _ in range(j%5))
        e=play(solved,seed);u=edge_word(e)
        if len(k)+cost+len(u)>23:k=()
        x=play(solved,k+tuple(v)+u)
        if edge_word(x)!=u or len(k)+cost+len(u)>23:raise ValueError(f'control budget {j} {kind} {len(k)} {cost} {len(u)} edge_equal={edge_word(x)==u}')
        targets.append((f'control:{j}:{kind}',x))
        control_middles[centre_key(play(solved,v))]=v
    prep=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='fto-fibre-target-') as tmp:
        d=Path(tmp)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'fibre_target_probe.cpp'),'-o',str(d/'probe')],check=True)
        with (d/'meta').open('wb') as f:
            f.write(solved+b''.join(moves)+bytes(AS+BS)+struct.pack('<I',len(ks)))
            for c,w in zip(cs,ks):f.write(c+bytes([len(w)]))
        (d/'targets').write_bytes(b''.join(x for _,x in targets))
        cmd=[d/'probe',a.factors,d/'meta',a.distance,a.union,a.fibre,d/'targets',d/'hits']
        if a.trace:cmd.append('trace')
        run=subprocess.run(cmd,
                           check=True,capture_output=True,text=True)
        data=(d/'hits').read_bytes()
    scanned=time.perf_counter()
    fmt=struct.Struct('<IIIQBQBBIIBB')
    if len(data)%fmt.size:raise ValueError('hit records')
    rows=list(fmt.iter_unpack(data))
    wanted={key for t,g,ci,u,lu,key,cost,hasb,bu,bv,du,dv in rows if not hasb}
    a_words={}
    if wanted:
        with tempfile.TemporaryDirectory(prefix='fto-fibre-centers-') as tmp:
            d=Path(tmp);sites=(tuple(range(24,36)),tuple(AS),tuple(BS))
            from array import array
            ci={c:i for i,c in enumerate(corners_idx)}
            cm=array('H',(ci[bytes(c[m[i]] for i in range(24))] for c in corners_idx for m in moves))
            with (d/'input').open('wb') as f:
                cm.tofile(f)
                for p in sites:f.write(bytes(p.index(m[i]) for m in moves for i in p))
                f.write(bytes(__import__('model').allow));f.write(struct.pack('<I',ci[solved[:24]]))
                for p in (AS,BS):
                    labels=sorted({solved[i] for i in p})
                    f.write(sum(labels.index(solved[i])<<(4*j) for j,i in enumerate(p)).to_bytes(8,'little'))
            for src,exe in [('global_checker_center_kernel.cpp','kernel'),('repeated_edge/fibre_find_center.cpp','find')]:
                subprocess.run(['c++','-O3','-std=c++17',str(ROOT/src),'-o',str(d/exe)],check=True)
            with (d/'input').open('rb') as f:
                subprocess.run([d/'kernel',d/'seed'],stdin=f,stdout=subprocess.DEVNULL,check=True)
            (d/'wanted').write_bytes(b''.join(struct.pack('<Q',k) for k in sorted(wanted)))
            trtext='\n'.join(' '.join(map(str,[p.index(m[i]) for p in (AS,BS) for i in p])) for m in moves)
            labels=[sorted({solved[i] for i in p}) for p in (AS,BS)]
            inp=' '.join(str(sum(labels[j].index(solved[i])<<(2*k) for k,i in enumerate(p)))
                         for j,p in enumerate((AS,BS)))+'\n'+trtext
            subprocess.run([d/'find',d/'seed',d/'found',d/'wanted'],input=inp,text=True,check=True)
            for key,g,u,v,gl,du,dv,cost in struct.iter_unpack('<QIIIBBBB',(d/'found').read_bytes()):
                w=word(g,gl);v0=tuple(w+word(u,du)+undo(word(v,dv))+undo(w))
                if len(v0)!=cost or centre_key(play(solved,v0))!=key or play(solved,v0)[:36]!=solved[:36]:
                    raise ValueError('centre witness')
                a_words[key]=v0
    hits={};controls=set();raw_budget=0;trace_budget=0
    for t,g,ci,u,lu,key,cost,hasb,bu,bv,du,dv in rows:
        name,x=targets[t];p,c=group[g]
        v=tuple(word(bu,du)+undo(word(bv,dv))) if hasb else a_words[key]
        if len(v)!=cost or centre_key(play(solved,v))!=key:raise ValueError('middle provenance')
        k=ks[ci];u=unpack(u,lu);y=step(c,step(x,p))
        if play(solved,k+v+u)!=y:raise ValueError('product alignment')
        turn=conjugate(p);back=[turn.index(m) for m in range(16)]
        raw=k+v+u
        raw_budget+=len(raw)<=23
        reduced=reduce_prefix(raw) if a.trace else raw
        if len(reduced)>23:continue
        trace_budget+=1
        answer=tuple(back[m] for m in undo(reduced))
        check(x,answer)
        if t>=real:controls.add(t)
        elif name not in hits or len(answer)<len(hits[name]):hits[name]=answer
    if len(controls)!=32:raise ValueError(f'controls {len(controls)}')
    r=dict(scope='Selected fixed-frame k v u product across 576 frames. u is the least-index shortest edge descent; '
                 'v is minimum recorded centre cost, B fibre wins ties, A fixes corners. '
                 'A negative result excludes only this selected product.',
           inputs={str(p):sha(p) for p in (a.factors,a.indexed,a.body,a.distance,a.union,a.fibre,
                    ROOT/'results/nested-factors-v1/banks-ab.json.gz',ROOT/'results/global-return-gaps.tsv')},
           trace_reduction=a.trace,raw_budget_matches=raw_budget,accepted_transporter_matches=trace_budget,
           targets=real,controls=len(controls),native=run.stderr.strip(),matches=len(rows),
           dual_verified_new=len(hits),witnesses={n:''.join(f'{m:x}' for m in w) for n,w in hits.items()},
           seconds=dict(prepare=prep-start,compile_scan=scanned-prep,
                        provenance_replay=time.perf_counter()-scanned,total=time.perf_counter()-start))
    a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
