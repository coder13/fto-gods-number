"""A disjoint index of FTO positions by corner-normalized centres and edge/corner pairs."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from functools import cache
from io import StringIO
import json
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from global_checker_route import A,B,B_SITES,factor
from global_checker_cells import ROOT,TOTAL
from model import identity,moves,require,rotations,solved,step
from pair_minimum import write_actions
from symmetry_census import GROUP,INDEX,UNIT,centres,corners,invert,mul

HOME=frozenset(i for i,(p,c) in enumerate(GROUP) if step(c,step(solved,p))==solved)
FRAME=frozenset(INDEX[r,identity] for r in rotations)
PROJ={mul(h,f):h for h in HOME for f in FRAME}
OUT=ROOT/'global-checker-panels.json'
INVERSE={h:next(t for t in HOME if mul(h,t)==0) for h in HOME}


@cache
def representative(j):
    # Right action. Reorienting by g changes j to g^-1 j g.
    subgroup,g=min((tuple(sorted(mul(mul(INVERSE[g],a),g) for a in j)),g) for g in HOME)
    return frozenset(subgroup),g


def coupling():
    # D(y) acts as T(y) on A and V(y) on B. Equip corners with y itself.
    def group(faces,slots):
        core,arcs=factor(faces,set(range(24))|set(slots))
        require(len(core)==len({p[:24] for p in core})==11520,'corner factor')
        return {p[:24]:p for p in core}
    v=group(A,B_SITES)
    t=group(B,set(range(36,60))-set(B_SITES))
    require(v.keys()==t.keys(),'incompatible corners')
    d={y:y+identity[24:36]+bytes((v if j in B_SITES else t)[y][j]
                                for j in range(36,60)) for y in v}
    visible={step(solved,y):bytes(j-36 for j in p[36:]) for y,p in d.items()}
    require(len(visible)==11520,'invisible corner action')
    gens=[d[moves[j][:24]] for j in A]
    for g in gens:
        for x in d.values():
            require(step(x,g)==d[step(x,g[:24])],'coupling product')
    for r in rotations:
        require(d[r[:24]][36:]==r[36:],'frame lift')
    require(len(HOME)==48 and len(FRAME)==12 and len(PROJ)==576,'split')
    for h in HOME:
        p,c=GROUP[h]
        inv=bytes(p.index(i) for i in identity)
        for g in gens:
            a=step(inv,step(g,p))
            require(a==d[a[:24]],'conjugation')
        for f in FRAME:
            require(PROJ[mul(f,h)]==h,'frame normality')
    return visible


def edges():
    actions=StringIO()
    write_actions(actions)
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'edges'
        run(['c++','-O3','-std=c++17',ROOT.parent/'pair_minimum.cpp','-o',exe],check=True)
        report=run([exe,'--edge-census'],input=actions.getvalue(),capture_output=True,
                   text=True,check=True).stdout
    count=Counter()
    large=defaultdict(list)
    for line in report.splitlines():
        key,size=line.split()
        if size=='1':
            count[UNIT]+=1
            continue
        e=bytes(int(x,16)+24 for x in key)
        h=frozenset(i for i,(p,c) in enumerate(GROUP)
                    if all(c[e[p[j]-24]]==e[j-24] for j in range(24,36)))
        require(len(h)==int(size)==len({PROJ[a] for a in h}),'bad edge lift')
        count[h]+=1
        if len(h)>=4:
            large[h].append(e)
    require(sum(count.values())==416888 and
            sum(n*(576//len(h)) for h,n in count.items())==239500800,'edge orbits')
    return count,large


def divide(n,d):
    require(n%d==0,'fractional count')
    return n//d


def distribution(edge_counts):
    # First fix the edge in its orbit, leaving H. Then fix the corners.
    # K <= H acts faithfully on normalized centres via PROJ.
    pairs=invert(HOME,centres)
    panels=Counter()
    for s,n in pairs.items():
        panels[len(s)]+=len(s)*n
    sectors={k:divide(v,48) for k,v in sorted(panels.items())}
    joint=Counter()
    bases=Counter()
    products=Counter()
    for h,cnt in edge_counts.items():
        for k,m in invert(h,corners).items():
            if not m: continue
            j=frozenset(PROJ[a] for a in k)
            require(len(j)==len(k) and j in pairs,'projection')
            weight=cnt*m*(576//len(h))
            bases[len(j)]+=weight*len(j)
            products[representative(j)[0]]+=weight*len(j)
            for l,n in pairs.items():
                order=len(j&l)
                joint[len(l),order]+=weight*n*order
    bases={k:divide(v,576) for k,v in sorted(bases.items())}
    lines={a:{b:divide(joint[a,b],576) for b in sectors if joint[a,b]} for a in sectors}
    reference=json.loads((ROOT/'symmetry-census.json').read_text())['full_state_classes_by_stabilizer']
    require({str(b):sum(r.get(b,0) for r in lines.values()) for b in sectors}==reference,
            'full symmetry count')
    for a,r in lines.items():
        require(sum(cnt*(48//b) for b,cnt in r.items())==
                sectors[a]*(48//a)*229920768000,'position mass per panel type')
        require(all(a%b==0 for b in r),'order divisibility')
    require(sum(bases.values())==4790107248 and
            sum(v*(48//k) for k,v in sectors.items())*229920768000==TOTAL,
            'sector size')
    require(lines[48]=={k:2*n for k,n in bases.items()},'two fully invariant panels')
    blocks=[]
    for j,v in sorted(products.items(),key=lambda x:(len(x[0]),sorted(x[0]))):
        width=Counter()
        for l,n in pairs.items():
            width[len(j&l)]+=n*len(j&l)
        widths={k:divide(n,len(j)) for k,n in sorted(width.items()) if n}
        require(sum(n*(len(j)//k) for k,n in widths.items())==369600**2,'product width')
        blocks.append(dict(subgroup=sorted(j),bases=divide(v,576),columns=widths))
    for b in sectors:
        require(sum(u['bases']*u['columns'].get(b,0) for u in blocks)==int(reference[str(b)]),
                'product total')
    lean=(ROOT.parents[2]/'lean/Fto/Lower/GlobalCheckerPanels.lean').read_text()
    rows=',\n'.join(f"  ⟨{len(u['subgroup'])},{u['bases']},{list(u['columns'].items())}⟩"
                    for u in blocks)
    require(f'def products : List Product := [\n{rows}]' in lean,'Lean table mismatch')
    return dict(patterns=sectors,edge_corner_bases=bases,full_classes=lines,products=blocks)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--save',action='store_true')
    opts=parser.parse_args()
    lift=coupling()
    counts,large=edges()
    result=distribution(counts)
    data=json.dumps(result,indent=2)+'\n'
    print(data,end='')
    if opts.save:
        OUT.write_text(data)
    else:
        require(data==OUT.read_text(),'report changed')
