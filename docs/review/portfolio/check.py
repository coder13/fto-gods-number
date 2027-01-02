"""Check a mixed 21/23 sufficient condition. Nothing here assumes optimality of the portfolio."""
from pairs import *
import hashlib
Astate=bytes.fromhex('0206000405070103060503000702040101040003020705061c1d1e1f18191a1b2021222324252925242626292527282a28272b2926242a2b272b2a28')
def which(x):
    return [oid[rank[part(act(x,sites[s]))]] for s,oid in enumerate([oid0,oid1])]
nearA={k for x in [Astate]+[act(Astate,p) for p in moves] for k in which(x)}
def check(sel,audit=False):
    sel=set(sel)
    out=[];force=[];route=[]
    for s,oid in enumerate([oid0,oid1]):
        ms=M[s]
        good={x for x,k in enumerate(oid) if k in sel}
        hits=defaultdict(list)
        for x in sorted(good):hits[x].append(())
        for i,m in enumerate(ms):
            for x in sorted(good):hits[m[x]].append((i^8,))
        for i,j in pairs.values():
            for x in sorted(good):hits[ms[i^8][ms[j^8][x]]].append((i,j))
        far=set(range(15400))-hits.keys()
        force.append(Counter(v[0] for v in hits.values() if len(v)==1 and len(v[0])==2))
        assert set(oid[x] for x in far)==set(range(698))-set().union(*(set(adj[i]) for i in sel))
        out.append([len(good),len(far)])
        if audit:
            maps=[local(m,s,s) for m in moves]
            actions=[tuple()]+[(i,) for i in range(16)]+list(pairs.values())
            for x,r in enumerate(P):
                if x in far:
                    tests=[rank[r]]+[ms[i][x] for i in range(16)]+[ms[j][ms[i][x]] for i in range(16) for j in range(16)]
                    assert not (set(tests)&good)
                    continue
                v=hits[x][0];z=r
                for i in v:z=act(z,maps[i])
                assert rank[part(z)] in good
    assert out[0]==out[1]
    u,f=out[0];n=15400
    k=u*(2*n-u);b=f*f
    forced=sum(v*force[1][w] for w,v in force[0].items())
    return dict(orbit_ids=sorted(sel),reps=[P[o0[i][0]].hex() for i in sorted(sel)],u=u,f=f,
                two_sided_forced_unnamed=forced,hit_by_A_or_neighbor=sorted(sel&nearA),
                named21=576*k,named23=576*b,obligation_percent=100*(k+b)/n**2,
                fixed_frame_count=(k+b)*576*11520*239500800)
if __name__=='__main__':
    print('A',which(Astate),'plus neighbors',sorted(nearA))
    opts=[check(select,True)]
    for line in Path('search.txt').read_text().splitlines():
        k,u,f,c,pc,*o=line.split()
        row=check(map(int,o))
        assert (row['u'],row['f'])==(int(u),int(f))
        opts.append(row)
    if Path('extra.txt').is_file():
        for l in Path('extra.txt').read_text().strip().splitlines():
            opts.append(check(map(int,l.split())))
    for r in opts:print(r['obligation_percent'],r['u'],r['f'],r['two_sided_forced_unnamed'],r['hit_by_A_or_neighbor'])
    chosen=min((row for row in opts if not row['hit_by_A_or_neighbor']),key=lambda r:r['obligation_percent'])
    assert check(chosen['orbit_ids'],True)==chosen
    print('selected',chosen)
    Path('portfolios.json').write_text(json.dumps(dict(original=opts[0],chosen=chosen,others=opts[1:]),indent=2)+'\n')
