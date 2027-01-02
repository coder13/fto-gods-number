"""Edge-only separation between certified rectangles and their physical side swaps."""
from global_checker_trim_rectangle import opening,play,solved,trits,signature,require,trimmed
from global_checker_rectangle_membership import btrits
from global_checker_rectangle_data import B
from global_checker_trim_rectangle import EXCLUDED
from model import ROOT,identity,step,rotations,moves
from collections import Counter
import re,time

def rows():
    def tuples(name,pat):
        text=(ROOT/('lean/Fto/Lower/'+name+'.lean')).read_text()
        return [tuple(map(int,t)) for t in re.findall(pat,text)]
    quad=r'⟨(\d+),(\d+),(\d+),(\d+)⟩'
    pair=r'⟨(\d+),(\d+)⟩'
    trim=tuples('TrimRectangleData',r'\(\((\d+),(\d+)\),(\d+)\)')
    require(len(trim)==2379,'trim')
    for i,j,a in trim:
        yield play(solved,opening((i,j))+trits(a)),11519 if trimmed((i,j),a) else 11520,0
    bank=tuples('NearRectangleData',quad)[1:] # skip Inhabited default
    codes=tuples('NearRectangleData',pair)+tuples('NearChunks',pair)
    require(len(bank)==104 and len(codes)==4629,'codes')
    for j,a in codes:
        yield play(solved,list(bank[j][:3])+trits(a)),11519,1
    for i,j,k,a in tuples('NearReverseData',quad):
        yield play(solved,[i,j,k]+trits(a)),11519,1

g=play(identity,B)
rings=[(i,g[i],g[g[i]]) for i in range(24,36) if i==min(i,g[i],g[g[i]])]
def oriented(x):
    y=bytearray(12)
    for i,j,k in rings:
        a,b,c=x[i],x[j],x[k]
        y[a-24],y[b-24],y[c-24]=b,c,a
    return bytes(y)

def main():
    start=time.monotonic()
    rows0=list(rows())
    sig={signature(s) for s,_,_ in rows0}
    require(len(sig)==len(rows0)==9940,'rows')
    require(sum(n*(933120-32*r) for _,n,r in rows0)==106839965237792,'mass')
    bridge=(ROOT/'lean/Fto/Lower/GlobalCheckerBBridge.lean').read_text()
    p=int(re.search(r'0x[0-9a-f]{120}',bridge).group(),16).to_bytes(60,'little')
    col=list(range(256));col[24:36]=p[24:36]
    c=bytes(col)
    require(step(p,p)==identity and solved[24:36]==step(solved,p)[24:36].translate(c),'swap')
    require(all(step(p,step(r,p)) in rotations for r in rotations),'rotation')
    swaptext=(ROOT/'lean/Fto/Lower/GlobalCheckerSwap.lean').read_text()
    colours=bytes(map(int,re.search(r'\[([0-9,]+)\s*\]',swaptext.replace('\n','').replace(' ','')).group(1).split(',')))
    require(colours[24:36]==c[24:36],'edge colours')
    require(len({step(play(identity,btrits(i)),r)[24:36] for r in rotations for i in range(81)})==972,'frame separation')
    # Independent representation: oriented triangle cycles, rotated
    # to least first label then sorted, using the individual B faces.
    triples=[]
    for m in B:
        f=moves[m]
        a=next(j for j in range(24,36) if f[j]!=j)
        triples.append((a,f[a],f[f[a]]))
    require(len(set(sum(triples,())))==12,'cycles')
    def key(z):
        out=[]
        for i,j,k in triples:
            a,b,d=z[i],z[j],z[k]
            out.append(min((a,b,d),(b,d,a),(d,a,b)))
        return tuple(sorted(out))
    keys={key(s) for s,_,_ in rows0}
    require(len(keys)==9940,'key count')
    # Conjugate B moves to A before applying them to the swapped input.
    from global_checker_rectangle_data import A
    require(all(step(moves[b],p)==step(p,moves[a]) for a,b in zip(A,B)),'face map')
    other=[play(identity,trits(i)) for i in range(81)]
    perm=[step(play(identity,btrits(i)),p) for i in range(81)]
    require(len(rings)==4 and all(step(g,r)[24:36]==step(r,g)[24:36]
        for r in rotations+[moves[m] for m in B]),'orientation')
    ori={oriented(x) for x,n,r in rows0}
    require(len(ori)==len(sig),'independent labels')
    hits=Counter()
    added=0; exact=0; skipped=0
    for x,n,r in rows0:
        t=x.translate(c)+bytes(196)
        keep=[i for i,u in enumerate(perm) if oriented(u.translate(t)) not in ori]
        swapped=step(x,p).translate(c)+bytes(196)
        require(keep==[i for i,u in enumerate(other) if key(u.translate(swapped)) not in keys],'second check')
        m=len(keep)
        exact+=n*sum(11520-int(r and i in EXCLUDED) for i in keep)
        skipped+=n*sum(11520-int(r and i in EXCLUDED) for i in range(81) if i not in keep)
        hits[m]+=1
        added+=n*max(0,m*11520-32*r)
    require(exact+skipped==106839965237792,'complement')
    print('conditional addition',exact,'union',106839965237792+exact,'unresolved overlap region',skipped)
    print('whole',hits[81],'partial',sum(hits.values())-hits[81]-hits[0],'empty',hits[0])
    print('disjoint edge trits',sum(k*v for k,v in hits.items()),'added floor',added,'total',added+106839965237792,'seconds',time.monotonic()-start)
if __name__=='__main__':main()
