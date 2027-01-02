"""Replay short body-preserving loops and price their corner coverage."""
import argparse,collections,gzip,hashlib,heapq,json,subprocess,tempfile,time
from operator import itemgetter
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import solved,identity,moves,allow,play,undo
from extend23 import check

def decode(n,word):
    return tuple((word>>(4*j))&15 for j in reversed(range(n)))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    p.add_argument('--depth',type=int,choices=(3,4,5,6),default=6);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);start=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);model=tmp/'model';model.write_bytes(solved+b''.join(moves)+allow)
        exe=tmp/'scan'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_name('corner_kernel_scan.cpp')),'-o',exe],check=True)
        compiled=time.perf_counter()-start
        run=subprocess.run([exe,model,str(a.depth),tmp/'pairs'],check=True,capture_output=True,text=True)
        scanned=time.perf_counter()-start
        loops={};n=0
        for line in (tmp/'pairs').read_text().splitlines():
            na,wa,nb,wb=map(int,line.split());u=decode(na,wa);v=decode(nb,wb)
            w=u+tuple(undo(v));assert play(solved,w)[24:]==solved[24:]
            for w in (w,tuple(undo(w))):
                k=play(identity,w)[:24]
                if k!=identity[:24] and (k not in loops or (len(w),w)<(len(loops[k]),loops[k])):loops[k]=w
            n+=1
    gens=sorted((len(w),k,w) for k,w in loops.items())
    dist={solved[:24]:(0,())};heap=[(0,(),solved[:24])]
    trans=[(d,itemgetter(*k),w) for d,k,w in gens if d<=23]
    while heap:
        d,w,s=heapq.heappop(heap)
        if (d,w)!=dist[s]:continue
        for cost,get,v in trans:
            nd=d+cost
            if nd>23:continue
            t=bytes(get(s));nw=w+v
            if (nd,nw)<dist.get(t,(24,())):
                dist[t]=(nd,nw);heapq.heappush(heap,(nd,nw,t))
    hist=collections.Counter(d for d,w in dist.values());digest=hashlib.sha256()
    with gzip.GzipFile(filename=str(a.output/'corners.tsv.gz'),mode='wb',mtime=0) as out:
        for s,(d,w) in sorted(dist.items()):
            x=s+solved[24:];assert play(solved,w)==x
            v=tuple(undo(w));check(x,v)
            line=(x.hex()+'\t'+''.join(f'{m:x}' for m in v)+'\n').encode()
            out.write(line);digest.update(line)
    report=dict(depth=a.depth,scanner=run.stderr.strip(),collision_pairs=n,
        generators=len(gens),generator_lengths=dict(sorted(collections.Counter(d for d,_,_ in gens).items())),
        corners_within_23=len(dist),corner_total=11520,histogram=dict(sorted(hist.items())),
        compile_s=compiled,scan_s=scanned-compiled,total_s=time.perf_counter()-start,
        witnesses_sha256=digest.hexdigest(),
        scope='Only loops derived from equal visible body at the solved frame, with one shortest representative per body. Distances are upper bounds using these loops, not exact FTO distances.')
    (a.output/'generators.tsv').write_text(''.join(k.hex()+'\t'+''.join(f'{m:x}' for m in w)+'\n' for d,k,w in gens))
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
