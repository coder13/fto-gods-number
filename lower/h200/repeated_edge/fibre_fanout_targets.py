"""Bounded identity-frame shortest-edge descent × frozen multi-fibre lookup."""
import argparse,gzip,json,random,struct,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import corner_tree,moves,play,solved,undo
from extend23 import check
from family_wave_mixed_incidence_verify import AS,BS
from global_checker_center_kernel import word
from fibre_targets import centre_key,sha,unpack

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('indexed','body','distance','a_costs','single_b','shards','output'):
        p.add_argument(n,type=Path)
    p.add_argument('--manifest',type=Path,required=True)
    p.add_argument('--count',type=int,default=64)
    p.add_argument('--cap',type=int,default=2000)
    a=p.parse_args()
    if a.output.exists() or a.cap<16 or a.count<1:p.error('fresh output and positive bounds required')
    start=time.perf_counter()
    corners=json.loads(gzip.decompress((ROOT/'results/nested-factors-v1/banks-ab.json.gz').read_bytes()))['corner']
    ks=[tuple(int(c,16) for c in r['scramble']) for r in corners]
    cs=[bytes.fromhex(r['state'])[:24] for r in corners]
    if len(ks)!=225 or any(play(solved,k)!=c+solved[24:] for c,k in zip(cs,ks)):raise ValueError('corner bank')
    ci=sorted(corner_tree())
    gaps=[bytes.fromhex(s.split()[0]) for s in (ROOT/'results/global-return-gaps.tsv').read_text().splitlines()]
    with gzip.open(a.indexed,'rt') as f:
        targets=[(f'index:{r}:{c}',ci[int(c)]+gaps[int(r)]) for r,c in (s.split() for s in f)]
    targets += [(f'body:{i}',bytes.fromhex(x)) for i,x in (s.split() for s in a.body.read_text().splitlines())]
    ids=sorted(random.Random(20270101).sample(range(len(targets)),min(a.count,len(targets))))
    targets=[targets[i] for i in ids]
    real=len(targets)
    manifest=json.loads(a.manifest.read_text())['shards']
    if sorted(r['shard'] for r in manifest)!=list(range(64)):raise ValueError('manifest shards')
    # Optional external manifest supplied beside shards. Verify it when present.
    if manifest:
        for row in manifest:
            if sha(a.shards/f"{row['shard']}.bin")!=row['sha256']:raise ValueError('shard digest')
    rng=random.Random(3701)
    with (a.shards/'0.bin').open('rb') as f:
        for j in range(16):
            while True:
                f.seek(18*rng.randrange((a.shards/'0.bin').stat().st_size//18))
                k,u,v,du,dv=struct.unpack('<QIIBB',f.read(18))
                if du+dv<=16:break
            mid=word(u,du)+undo(word(v,dv))
            if centre_key(play(solved,mid))!=k:raise ValueError('control middle')
            w=ks[1+j%16]+tuple(mid)
            if len(w)>23:w=mid
            x=play(solved,w)
            if x[24:36]!=solved[24:36]:raise ValueError('control edge')
            check(x,undo(w))
            targets.append((f'control:{j}',x))
    prep=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='fto-fibre-fanout-') as tmp:
        d=Path(tmp)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'fibre_fanout_target.cpp'),'-o',str(d/'probe')],check=True)
        (d/'meta').write_bytes(solved+b''.join(moves)+bytes(AS+BS)+struct.pack('<I',225)+b''.join(c+bytes([len(k)]) for c,k in zip(cs,ks)))
        (d/'targets').write_bytes(b''.join(x for _,x in targets))
        (d/'shards').write_text(str(a.shards.resolve())+'\n')
        run=subprocess.run([str(d/'probe'),str(d/'meta'),str(a.distance),str(a.a_costs),str(a.single_b),str(d/'targets'),str(d/'shards'),str(d/'hits'),str(a.cap)],capture_output=True,text=True,check=True)
        raw=(d/'hits').read_bytes()
    scanned=time.perf_counter()
    rows=[list(map(int,s.split())) for s in run.stdout.splitlines()]
    if len(rows)!=len(targets) or any(r[0]!=i for i,r in enumerate(rows)):raise ValueError('rows')
    if any(not r[5] for r in rows[real:]):raise ValueError('planted control missing')
    hits={}
    for t,ki,u,k,lu,bu,bv,du,dv in struct.iter_unpack('<IIQQBIIBB',raw):
        x=targets[t][1];v=word(bu,du)+undo(word(bv,dv))
        if centre_key(play(solved,v))!=k:raise ValueError('middle provenance')
        w=ks[ki]+tuple(v)+tuple(unpack(u,lu))
        if len(w)>23 or play(solved,w)!=x:raise ValueError('product provenance')
        answer=undo(w);check(x,answer)
        if t<real:hits[targets[t][0]]=''.join(f'{m:x}' for m in answer)
    report=dict(scope='Identity frame, raw ≤23 product; all shortest edge descents up to cap. '
                      'Baseline full A+single B; expanded all frozen B shards. Truncated searches give lower bounds. '
                      'Novelty is relative to this construction only.',
        seed=20270101,cap=a.cap,controls=16,targets=real,
        complete=sum(not r[1] for r in rows[:real]),
        deterministic_baseline=sum(r[2] for r in rows[:real]),
        all_descents_baseline=sum(r[3] for r in rows[:real]),
        deterministic_expanded=sum(r[4] for r in rows[:real]),
        all_descents_expanded=sum(r[5] for r in rows[:real]),
        new_vs_all_descents_baseline=len(hits),witnesses=hits,
        cases=[dict(id=n,truncated=bool(r[1]),detbase=bool(r[2]),base=bool(r[3]),detexpanded=bool(r[4]),expanded=bool(r[5])) for (n,_),r in zip(targets[:real],rows)],
        shard_manifest_verified=bool(manifest),
        inputs={str(q):sha(q) for q in (a.indexed,a.body,a.distance,a.a_costs,a.single_b,a.manifest)},
        seconds=dict(prepare=prep-start,compile_scan=scanned-prep,verify=time.perf_counter()-scanned,total=time.perf_counter()-start))
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('cases','inputs','witnesses')},indent=2))
if __name__=='__main__':main()
