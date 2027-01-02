"""Search actual-colour seven-turn substitutions using a 3+4 join."""
import argparse,gzip,hashlib,json,subprocess,tempfile,time
from pathlib import Path
from corner_kernel_report import identity,moves,allow,play,undo,check,decode
from audit_rows import native_end
from model import frames

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path);p.add_argument('prior',type=Path)
    p.add_argument('targets',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--limit',type=int);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);t=time.perf_counter()
    with gzip.open(a.base,'rt') as z: rows=[l.split() for l in z]
    original={bytes.fromhex(x) for _,x,w in rows}
    with gzip.open(a.prior,'rt') as z:
        prior=set()
        for line in z:
            fields=line.split()
            # State-first witnesses or key/state/solution receipts.
            raw=fields[0] if len(fields[0])==120 else fields[1]
            if len(raw)!=120:raise ValueError('invalid prior state')
            prior.add(bytes.fromhex(raw))
    targets={bytes.fromhex(x):label for label,x in (l.split() for l in a.targets.read_text().splitlines())}
    if a.limit is not None: rows=rows[:a.limit]
    paths=[]
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp); model=d/'model';model.write_bytes(identity+b''.join(moves)+allow)
        src=d/'source';out=d/'hits';exe=d/'scan'
        with src.open('wb') as f:
            for _,raw,w in rows:
                x=bytes.fromhex(raw);sol=tuple(int(c,16) for c in w)
                frame=native_end(x,sol);u=tuple(undo(sol))
                assert frame in frames and play(frame,u)==x and len(u)<=23
                paths.append((frame,u,x))
                f.write(frame+bytes([len(u)])+bytes(u)+bytes(23-len(u)))
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_name('conditional_join_scan.cpp')),'-o',exe],check=True)
        prepared=time.perf_counter()
        proc=subprocess.run([exe,model,src,out],capture_output=True,text=True,check=True)
        scanned=time.perf_counter()
        found={};matches=0
        with out.open() as f:
            for line in f:
                row,j,na,wa,nb,wb=map(int,line.split());frame,u,x=paths[row]
                n=na+nb;w=(wa<<(4*nb))|wb
                alt=decode(n,w);v=u[:j]+alt+u[j+7:];y=play(frame,v)
                assert y[24:]==x[24:] and y[:24]!=x[:24] and len(v)<=len(u)
                matches+=1
                if y in original:continue
                answer=tuple(undo(v))
                if y not in found or (len(answer),answer)<(len(found[y][0]),found[y][0]):
                    found[y]=(answer,row,j,n,w)
    fresh={x:v for x,v in found.items() if x not in prior}
    for x,(w,*_) in found.items(): check(x,w)
    digest=hashlib.sha256()
    with gzip.GzipFile(filename=str(a.output/'witnesses.tsv.gz'),mode='wb',mtime=0) as z:
        for x,(w,row,j,n,alt) in sorted(fresh.items()):
            check(x,w)
            line=(x.hex()+'\t'+''.join(f'{m:x}' for m in w)+f'\t{row}\t{j}\t{n}\t{alt}\n').encode()
            z.write(line);digest.update(line)
    hits=[(label,x.hex(),''.join(f'{m:x}' for m in fresh[x][0])) for x,label in targets.items() if x in fresh]
    (a.output/'target-hits.tsv').write_text(''.join('\t'.join(r)+'\n' for r in sorted(hits)))
    report=dict(source_rows=len(rows),scanner=proc.stderr.strip(),substitutions=matches,
        distinct_new_vs_base=len(found),overlap_prior=len(set(found)&prior),
        fresh_vs_base_and_prior=len(fresh),targets=len(targets),fresh_target_hits=len(hits),
        prepare_s=prepared-t,scan_s=scanned-prepared,total_s=time.perf_counter()-t,
        witness_sha256=digest.hexdigest(),
        scope='One actual-colour-preserving replacement of a seven-turn segment by a path of at most seven turns. Positive witnesses only; novelty relative to supplied base and prior.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
