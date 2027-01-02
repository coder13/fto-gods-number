"""Compare real repeated-edge jobs through serial and shared scanners on CPU."""
import argparse,gzip,hashlib,json,shutil,subprocess,tempfile,time
from pathlib import Path
import benchmark as B
import producer as R

HERE=Path(__file__).resolve().parent
PAIRS=(0,1,38)

def run(root,tools,source,hashes,batch):
    root.mkdir();start=time.perf_counter();staged=[]
    for pair in PAIRS:
        dest=root/f'pair-{pair:02}'
        B.stage.prepare(pair,dest,source,0,hashes)
        staged.append(dest)
    stage_s=time.perf_counter()-start;t=time.perf_counter()
    manifest=root/'jobs.tsv'
    manifest.write_text(''.join(
        f'{d}/input.bin\t{j}\t{(d/f"bank{j}.tokens").resolve()}\t{d}/bank{j}.hits\n'
        for d in staged for j in range(2)))
    if batch:
        subprocess.run([tools/'batch',manifest],check=True)
    else:
        for d in staged:
            for j in range(2):
                subprocess.run([tools/'single',d/'input.bin',str(j),d/f'bank{j}.tokens',
                                d/f'bank{j}.hits'],check=True)
    scan_s=time.perf_counter()-t;t=time.perf_counter()
    with gzip.open(B.ROOT/'results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz','rt') as f:
        baseline={bytes.fromhex(l.split('\t')[1]) for l in f}
    prior=set(baseline);union=set();reports=[]
    for pair,d in zip(PAIRS,staged):
        keys,report=B.verify_pair(pair,d,[d/'bank0.hits',d/'bank1.hits'],baseline)
        union.update(keys);reports.append(dict(pair=pair,**report))
    assert union<=baseline and not (union-baseline)
    digest=hashlib.sha256(b''.join(sorted(union))).hexdigest()
    return dict(stage_s=stage_s,scan_s=scan_s,verify_s=time.perf_counter()-t,
        total_s=time.perf_counter()-start,unique=len(union),fresh_vs_body6576=len(union-prior),
        union_sha256=digest,pairs=reports)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('report',type=Path)
    p.add_argument('--tokens',type=int,default=100000)
    p.add_argument('--evidence',type=Path);p.add_argument('--seed-offset',type=int,default=0);a=p.parse_args()
    if a.evidence:a.evidence.mkdir(parents=True,exist_ok=False)
    assert 0<a.tokens<=1000000 and not a.report.exists()
    if a.seed_offset:
        original_bodies=R.bodies
        R.bodies=lambda edge,seed:original_bodies(edge,seed+a.seed_offset)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);tools=root/'tools';tools.mkdir()
        for src,out in (('scan_replay.cu','single'),('scan_replay_batch.cu','batch')):
            subprocess.run(['c++','-x','c++','-O3','-std=c++17',str(HERE/src),'-o',str(tools/out)],check=True)
        source=root/'sources';source.mkdir();t=time.perf_counter();hashes={}
        ids=sorted({j[0] for i in PAIRS for j in R.PAIRS[i][1]})
        for idx in ids:
            src=R.SRC/f'g{idx}.right';assert R.sha(src)==R.BY_ID[idx]['raw']
            with src.open('rb') as f:(source/f'g{idx}.right').write_bytes(f.read(8*a.tokens))
            hashes[str(idx)]=R.sha(source/f'g{idx}.right')
        source_s=time.perf_counter()-t;runs=[]
        for mode in (False,True):
            dest=root/str(mode)
            result=run(dest,tools,source,hashes,mode)
            runs.append(dict(mode='batch' if mode else 'serial',**result))
            if mode and a.evidence:
                import csv
                from quotient_audit import EdgeCanonical,key
                from extend23 import rename,check
                can=EdgeCanonical();records={}
                for pair in PAIRS:
                    src=dest/f'pair-{pair:02}'/'verified.tsv.gz'
                    shutil.copyfile(src,a.evidence/f'pair-{pair:02}.tsv.gz')
                    with gzip.open(src,'rt') as f:
                        for row in csv.DictReader(f,delimiter='\t'):
                            x=bytes.fromhex(row['position'])
                            k,g,h=key(can,x)
                            w=tuple(rename(can.can.group[g][0],[int(c,16) for c in row['solution']]))
                            if k not in records or (len(w),w)<(len(records[k][1]),records[k][1]):
                                records[k]=(h,w)
                with gzip.open(a.evidence/'canonical.tsv.gz','wt') as f:
                    for k,(h,w) in sorted(records.items()):
                        check(k,w)
                        f.write(k.hex()+'\t'+str(h)+'\t'+''.join(f'{m:x}' for m in w)+'\n')
            shutil.rmtree(dest)
        assert runs[0]['union_sha256']==runs[1]['union_sha256']
        assert runs[0]['fresh_vs_body6576']==runs[1]['fresh_vs_body6576']
        report=dict(cpu_only=True,pairs=PAIRS,seed_offset=a.seed_offset,tokens_per_source=a.tokens,source_count=len(ids),
            source_check_and_prefix_copy_s=source_s,runs=runs,
            scope='Real paired inputs with bounded archived token prefixes. Includes staging, scanning, dual replay and scoped union. Source generation and compilation excluded. No GPU or global novelty claim.')
        a.report.write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({k:v for k,v in report.items() if k!='runs'},indent=2))
        for r in runs:print(r['mode'],r['total_s'],r['unique'],r['fresh_vs_body6576'])
if __name__=='__main__':main()
