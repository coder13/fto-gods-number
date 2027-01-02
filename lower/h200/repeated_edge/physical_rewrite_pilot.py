"""Replace equal-body physical six-turn segments in known solutions."""
import argparse,collections,gzip,hashlib,json,subprocess,tempfile,time
from functools import lru_cache
from pathlib import Path
from corner_kernel_report import solved,identity,moves,allow,play,undo,check,decode
from audit_rows import native_end
from model import frames,group_actions
from extend23 import rename
from inverse_six_test import conjugate

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path);p.add_argument('targets',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--no-symmetry',action='store_true')
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);start=time.perf_counter()
    with tempfile.TemporaryDirectory() as d:
        d=Path(d);model=d/'model';model.write_bytes(identity+b''.join(moves)+allow)
        exe=d/'scan'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_name('corner_kernel_scan.cpp')),'-o',exe],check=True)
        run=subprocess.run([exe,model,'6',d/'pairs'],capture_output=True,text=True,check=True)
        pairs=[(decode(int(n),int(w)),decode(int(m),int(v)))
               for n,w,m,v in (l.split() for l in (d/'pairs').read_text().splitlines())]
    # Each pair has exactly the same permutation on sites 24..59.
    # Transport by move automorphisms; retain all distinct corner actions.
    turnmaps={tuple(range(16))} if a.no_symmetry else {conjugate(p) for p,c in group_actions()}
    choices={}
    @lru_cache(200000)
    def perm(w):return play(identity,w)
    for u,v in pairs:
        for table in turnmaps:
            x=tuple(table[m] for m in u);y=tuple(table[m] for m in v)
            px,py=perm(x),perm(y)
            assert px[24:]==py[24:]
            if px[:24]==py[:24]:continue
            bucket=choices.setdefault(px[24:],{})
            for w,q in ((x,px),(y,py)):
                if q[:24] not in bucket or w<bucket[q[:24]]:bucket[q[:24]]=w
    setup=time.perf_counter()-start
    with gzip.open(a.base,'rt') as z:
        rows=[l.split() for l in z]
    original={bytes.fromhex(x) for _,x,w in rows}
    targets={bytes.fromhex(x):label for label,x in (l.split() for l in a.targets.read_text().splitlines())}
    found={};windows=matches=0
    for _,raw,w in rows:
        x=bytes.fromhex(raw);sol=tuple(int(c,16) for c in w)
        f=native_end(x,sol);assert f in frames
        u=tuple(undo(sol));assert play(f,u)==x
        for j in range(len(u)-5):
            part=u[j:j+6];q=perm(part);windows+=1
            bucket=choices.get(q[24:])
            if not bucket:continue
            for alt,word in bucket.items():
                if alt==q[:24]:continue
                matches+=1
                v=u[:j]+word+u[j+6:];y=play(f,v)
                assert y[24:]==x[24:] and len(v)==len(u)
                if y in original:continue
                ans=tuple(undo(v))
                if y not in found or ans<found[y]:found[y]=ans
    with gzip.GzipFile(filename=str(a.output/'witnesses.tsv.gz'),mode='wb',mtime=0) as z:
        h=hashlib.sha256()
        for x,w in sorted(found.items()):
            check(x,w)
            line=(x.hex()+'\t'+''.join(f'{m:x}' for m in w)+'\n').encode();z.write(line);h.update(line)
    hits=[(label,x.hex(),''.join(f'{m:x}' for m in found[x])) for x,label in targets.items() if x in found]
    (a.output/'target-hits.tsv').write_text(''.join('\t'.join(r)+'\n' for r in sorted(hits)))
    report=dict(physical_pairs=len(pairs),move_automorphisms=len(turnmaps),body_segments=len(choices),
        source_rows=len(rows),windows=windows,substitutions=matches,new_vs_base=len(found),
        target_rows=len(targets),target_hits=len(hits),setup_s=setup,total_s=time.perf_counter()-start,
        witness_sha256=h.hexdigest(),scope='One equal-physical-body six-turn replacement in each frozen source path. New only vs supplied base; dual-model replay.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
