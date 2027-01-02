"""Exchange tails across exactly equal intermediate bodies on a fixed 8-body ledger."""
from global_checker_panel_splice import *
def run():
    t=perf_counter()
    gaps,rows=load()
    seam="--seam" in sys.argv
    bank=defaultdict(dict)
    data=[]
    if '--control-bank' in sys.argv:
        from global_checker_panel_gaps import corners
        with gzip.open(d/'four/family.txt.gz','rt') as f:
            body=bytes.fromhex(next(f).split()[1])
            rows.update((c+body,l.strip()) for c,l in zip(sorted(corners),f,strict=True))
    targets={x[24:] for x in gaps}
    for x,raw in rows.items():
        w=bytes(int(c,16) for c in raw)
        data.append((x,w))
        y=x
        for j,m in enumerate(w[:10],1):
            y=step(y,moves[m])
            k=bank[y[24:]]
            cost=len(w)-j
            key=(y[:24],w[j] if seam and cost else -1)
            if key not in k or cost<k[key][0]:
                k[key]=(cost,len(data)-1)
    print('build',len(bank),sum(map(len,bank.values())),max(map(len,bank.values())),perf_counter()-t,flush=True)
    out={}
    counts=Counter()
    from model import identity
    used=set()
    for x,w in data:
        if x[24:] not in targets:continue
        y=x
        for j,m in enumerate(w[:10],1):
            y=step(y,moves[m])
            if len(bank[y[24:]])==1:continue
            key=(x[24:],w[:j])
            if key in used:continue
            used.add(key)
            perm=play(identity,undo(w[:j]))[:24]
            for (c,m0),(n,i) in bank[y[24:]].items():
                if c==y[:24]:continue
                if j+n>23:
                    if not seam or j+n>25 or (m0&7)!=(m&7):continue
                    if j+n==25 and m0==m:continue
                    counts['long']+=1
                counts['eligible']+=1
                z=step(c,perm)+x[24:]
                if z not in gaps or z in out:continue
                donor,v=data[i]
                tail=v[len(v)-n:]
                require(play(donor,v[:len(v)-n])==c+y[24:] and z[24:]==x[24:],'seam')
                sol=w[:j]+tail
                if len(sol)>23:
                    counts[len(sol)]+=1
                    sol=w[:j-1]+(bytes([m^8]) if m==m0 else b'')+tail[1:]
                check(z,list(sol))
                out[z]=''.join(format(a,'x') for a in sol)
                counts['cross' if donor[24:]!=x[24:] else 'same']+=1
                counts[j]+=1
    print('prefixes',len(used),'exchange',len(out),counts,perf_counter()-t)
    old={bytes.fromhex(l.split()[0]) for l in Path(sys.argv[1]).read_text().splitlines()}
    print('overlap',len(old&out.keys()))
    Path(sys.argv[2]).write_text(''.join(x.hex()+'\t'+out[x]+'\n' for x in sorted(out.keys()-old)))
if __name__=='__main__':run()
