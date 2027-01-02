"""Matched CPU pipeline comparison with optional native fixture generation."""
import argparse, gzip, hashlib, json, subprocess, tempfile, time
from pathlib import Path
from statistics import median
import benchmark as B
import producer as R
from dual_replay import DualVerifier
from fast_setup import setup_job
from native_body_shuffle import NativeBodies

HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--tokens',type=int,default=100000)
    a=p.parse_args()
    if a.output.exists() or not 0<a.tokens<=1000000:p.error('fresh output and bounded token count required')
    pairs=(0,1,38);original_bodies=R.bodies;original_setup=R.setup_job
    start=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);exe=root/'scan'
        subprocess.run(['c++','-x','c++','-O3','-std=c++17',str(HERE/'scan_replay.cu'),'-o',str(exe)],check=True)
        source=root/'sources';source.mkdir()
        ids=sorted({j[0] for pair in pairs for j in R.PAIRS[pair][1]})
        hashes={}
        for idx in ids:
            src=R.SRC/f'g{idx}.right'
            if R.sha(src)!=R.BY_ID[idx]['raw']:raise ValueError('source digest')
            with src.open('rb') as f:(source/f'g{idx}.right').write_bytes(f.read(8*a.tokens))
            hashes[str(idx)]=R.sha(source/f'g{idx}.right')
        ready=time.perf_counter()
        with NativeBodies() as native, DualVerifier(2,reverse_physical=True,simd_reverse=True) as dual:
            compiled=time.perf_counter()
            R.setup_job=setup_job
            runs=[];expected=None
            try:
                for cycle,order in enumerate((('python','native'),('native','python'),('python','native'))):
                    for variant in order:
                        R.bodies=original_bodies if variant=='python' else native
                        d=root/f'{cycle}-{variant}';d.mkdir()
                        t=time.perf_counter()
                        stages=[]
                        for pair in pairs:
                            target=d/f'pair-{pair}'
                            B.stage.prepare(pair,target,source,0,hashes)
                            stages.append(target)
                        staged=time.perf_counter()
                        for target in stages:
                            for j in range(2):
                                subprocess.run([exe,target/'input.bin',str(j),target/f'bank{j}.tokens',
                                                target/f'bank{j}.hits'],check=True)
                        scanned=time.perf_counter()
                        union=set();exports=[]
                        for pair,target in zip(pairs,stages):
                            keys,_=B.verify_pair(pair,target,[target/'bank0.hits',target/'bank1.hits'],
                                                 set(),dual=dual,chunk_play=True)
                            dual.reset()
                            union.update(keys)
                            with gzip.open(target/'verified.tsv.gz','rb') as f:
                                exports.append(hashlib.sha256(f.read()).hexdigest())
                        end=time.perf_counter()
                        result=(len(union),hashlib.sha256(b''.join(sorted(union))).hexdigest(),exports)
                        if expected is None:expected=result
                        if result!=expected:raise ValueError('pipeline output differs')
                        runs.append(dict(round=cycle,variant=variant,stage_s=staged-t,scan_s=scanned-staged,
                                         dual_replay_export_s=end-scanned,total_s=end-t))
            finally:R.bodies=original_bodies;R.setup_job=original_setup
    report=dict(scope='CPU scanner, three matched real pairs, dual model replay and exact raw full-state union. '
                      'Compilation, source validation and prefix copying reported separately. No GPU or new coverage.',
                pairs=pairs,tokens_per_bank=a.tokens,source_count=len(ids),
                source_and_scanner_setup_s=ready-start,verifier_and_native_compile_s=compiled-ready,
                unique=expected[0],union_sha256=expected[1],export_sha256=expected[2],runs=runs,
                median_total_s={v:median(r['total_s'] for r in runs if r['variant']==v)
                                for v in ('python','native')})
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report['median_total_s']))
if __name__=='__main__':main()
