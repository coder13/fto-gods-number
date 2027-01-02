"""Join verified paths at equal intermediate visible bodies."""
import argparse,collections,gzip,hashlib,json,time
from operator import itemgetter
from pathlib import Path
from corner_kernel_report import identity,moves,play,undo,check
from audit_rows import native_end
from model import frames,step

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('targets',type=Path)
    p.add_argument('output',type=Path);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);t=time.perf_counter()
    with gzip.open(a.source,'rt') as f: raw=[l.rstrip("\n").split("\t") for l in f]
    rows=[];original=set();body=None
    for _,s,w in raw:
        x=bytes.fromhex(s);sol=tuple(int(c,16) for c in w)
        if body is None:body=x[24:]
        assert x[24:]==body and len(sol)<=23
        frame=native_end(x,sol);u=tuple(undo(sol))
        assert frame in frames and play(frame,u)==x
        states=[frame]
        for m in u:states.append(step(states[-1],moves[m]))
        suffix=[identity]*(len(u)+1)
        for j in reversed(range(len(u))):suffix[j]=step(moves[u[j]],suffix[j+1])
        rows.append((u,states,suffix));original.add(x)
    setup=time.perf_counter()-t
    found={};groups={}
    for i,(u,states,suffix) in enumerate(rows):
        for j,s in enumerate(states):
            g=groups.setdefault(s[24:],({},{}))
            key=s[:24];old=g[0].get(key)
            if old is None or j<old[1]:g[0][key]=(i,j)
            key=suffix[j][:24];old=g[1].get(key)
            if old is None or len(u)-j<len(rows[old[0]][0])-old[1]:g[1][key]=(i,j)
    stats=dict(groups=len(groups),cross_pairs=0,eligible=0)
    for prefixes,suffixes in groups.values():
        if len(prefixes)<2 or len(suffixes)<2:continue
        for i,j in prefixes.values():
            u,states,_=rows[i]
            for k,l in suffixes.values():
                stats['cross_pairs']+=1
                v,_,perms=rows[k]
                if j+len(v)-l>23:continue
                stats['eligible']+=1
                corner=bytes(itemgetter(*perms[l][:24])(states[j]))
                x=corner+body
                if x in original:continue
                w=tuple(undo(u[:j]+v[l:]))
                if x not in found or (len(w),w)<(len(found[x][0]),found[x][0]):
                    found[x]=(w,i,j,k,l)
    targets={bytes.fromhex(x):label for label,x in (l.split() for l in a.targets.read_text().splitlines())}
    h=hashlib.sha256()
    with gzip.GzipFile(filename=str(a.output/'witnesses.tsv.gz'),mode='wb',mtime=0) as out:
        for x,(w,i,j,k,l) in sorted(found.items()):
            u=rows[i][0][:j]+rows[k][0][l:]
            frame=rows[i][1][0]
            assert play(frame,u)==x
            check(x,w)
            line=(x.hex()+'\t'+''.join(f'{m:x}' for m in w)+f'\t{i}\t{j}\t{k}\t{l}\n').encode()
            out.write(line);h.update(line)
    hits=[(label,x.hex(),''.join(f'{m:x}' for m in found[x][0])) for x,label in targets.items() if x in found]
    (a.output/'target-hits.tsv').write_text(''.join('\t'.join(r)+'\n' for r in sorted(hits)))
    report=dict(source_rows=len(rows),distinct_source=len(original),new_vs_source=len(found),
        target_rows=len(targets),target_hits=len(hits),join=stats,
        setup_s=setup,total_s=time.perf_counter()-t,witness_sha256=h.hexdigest(),
        scope='One join of prefixes and suffixes at equal visible intermediate bodies, allowing different split depths. Solutions replayed in both models; novelty relative to source only.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='splits'},indent=2))
if __name__=='__main__':main()
