"""Compare source-grouped CPU scan against the existing per-bank CPU scanner."""
import argparse, hashlib, json, subprocess, tempfile, time
from pathlib import Path
import producer as R

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path);p.add_argument('--pairs',nargs='+',type=int,default=list(range(48)))
    p.add_argument('--limit',type=int,default=100000)
    a=p.parse_args();assert a.limit>=0 and len(set(a.pairs))==len(a.pairs)
    a.output.mkdir(parents=True,exist_ok=False);start=time.perf_counter()
    here=Path(__file__).resolve().parent
    for src,out,extra in [('scan_grouped.cpp','grouped',[]),('scan_replay.cu','legacy',['-x','c++'])]:
        subprocess.run(['c++','-O3','-std=c++17',*extra,str(here/src),'-o',str(a.output/out)],check=True)
    compiled=time.perf_counter();source_dir=a.output/'tokens';source_dir.mkdir()
    ids=sorted({j[0] for pair in a.pairs for j in R.PAIRS[pair][1]})
    for i in ids:
        src=R.SRC/f'g{i}.right'
        assert R.sha(src)==R.BY_ID[i]['raw']
        dst=source_dir/f'g{i}.right'
        if a.limit:
            with src.open('rb') as f:dst.write_bytes(f.read(a.limit*8))
        else:dst.symlink_to(src.resolve())
    sources=time.perf_counter();manifest=[];jobs=[]
    for pair in a.pairs:
        _,js,_,key=R.PAIRS[pair];bs=R.bodies(bytes.fromhex(key),20261231+pair)
        details=[R.setup_job(j,bs) for j in js]
        d=a.output/f'pair-{pair:02}';d.mkdir()
        data=bytearray(b''.join(R.moves+R.frames)+b''.join(R.END.core))
        for face,h,targets,rows,q,tind in details:
            data+=bytes([face])+R.END.trit[tind]+q+b''.join(rows)
        inp=d/'input.bin';inp.write_bytes(data)
        for bank,(i,_,_) in enumerate(js):
            tok=source_dir/f'g{i}.right';out=d/f'group-{bank}.hits'
            manifest.append(f'{i} {tok.resolve()} {pair} {bank} {inp.resolve()} {out.resolve()}\n')
            jobs.append((inp,bank,tok,d/f'legacy-{bank}.hits',out))
    mf=a.output/'jobs.txt';mf.write_text(''.join(manifest))
    ready=time.perf_counter()
    # Alternate order on repeat invocations by setting FTO_GROUP_FIRST.
    import os
    def legacy():
        for inp,b,tok,out,_ in jobs:
            subprocess.run([str(a.output/'legacy'),str(inp),str(b),str(tok),str(out)],check=True)
    def grouped():
        subprocess.run([str(a.output/'grouped'),str(mf)],check=True)
    timings={}
    for name,fn in ([('grouped',grouped),('legacy',legacy)] if os.getenv('FTO_GROUP_FIRST') else [('legacy',legacy),('grouped',grouped)]):
        t=time.perf_counter();fn();timings[name]=time.perf_counter()-t
    t=time.perf_counter();digest=hashlib.sha256();hits=0
    for _,_,_,old,new in jobs:
        x=old.read_bytes();assert x==new.read_bytes()
        digest.update(x);hits+=len(x.splitlines())
    report=dict(pairs=len(a.pairs),sources=len(ids),jobs=len(jobs),limit=a.limit,
      compile_s=compiled-start,source_check_s=sources-compiled,stage_s=ready-sources,
      scan_s=timings,comparison_s=time.perf_counter()-t,hits=hits,
      sha256=digest.hexdigest(),scope='CPU scanner only; includes process setup and output sorting. Source generation excluded. Exact hit files compared; no new coverage credited.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
