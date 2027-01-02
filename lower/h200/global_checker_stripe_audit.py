"""Audit frozen shared-edge masks against full-state and symbolic baselines.

Pair directories contain report.json, bodies.bin.gz, verified.tsv.gz and
bank{0,1}.mask.gz. The frozen regression pair is included by default.
"""
import argparse,csv,gzip,hashlib,io,json,subprocess,tarfile,tempfile
from collections import Counter,defaultdict
from pathlib import Path
from random import Random
from extend23 import check,rename
from family_wave_mixed_incidence_verify import AS,BS
from global_checker_route import A as FACES_A,B as FACES_B
from global_checker_target_ownership import Canonical
from global_checker_stripe_capacity import spectral_cut
from model import corner_tree,group_actions,parity,play,require,solved,undo

ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'lower/h200/results/global-checker-stripe-audit-v1'

def sha(b):return hashlib.sha256(b).hexdigest()
def unzip(p):return gzip.decompress(p.read_bytes())
def rows(b):return csv.DictReader(io.StringIO(b.decode()),delimiter='\t')
def chunks(b,n):
    require(len(b)%n==0,'record width')
    return [b[i:i+n] for i in range(0,len(b),n)]
def check_manifest(d):
    m=json.loads((d/'manifest.json').read_text())
    for p,h in m['sha256'].items():require(sha((d/p).read_bytes())==h,'frozen '+p)
    return m

def pair_data(folder):
    meta=json.loads((folder/'report.json').read_text())
    bodies=chunks(unzip(folder/'bodies.bin.gz'),36)
    masks=[unzip(folder/f'bank{j}.mask.gz') for j in range(2)]
    require(all(len(x)==4096*1440 for x in masks),'mask dimensions')
    require([sha(x) for x in masks]==meta['mask_sha256'],'mask hashes')
    return meta,bodies,masks,unzip(folder/'verified.tsv.gz')

def regression(d):
    meta=json.loads((d/'repeat-report.json').read_text())
    meta['jobs']=meta['lists']
    raw=unzip(d/'repeat.tsv.gz')
    return meta,chunks((d/'repeat-bodies.bin').read_bytes(),36),None,raw

def palette_orbits(core,sites):
    local={v:i for i,v in enumerate(sites)}
    perms={tuple(local[p[i]] for i in sites) for p in core}
    require(len(perms)==11520,'palette action')
    seed=bytes(solved[i] for i in sites)
    # Each site action fixes the palette labels. Enumerate the 66 orbits.
    start=bytes(sorted(seed));lookup={};sizes=[];r=start
    while len(lookup)<369600:
        if r not in lookup:
            orbit={bytes(r[i] for i in p) for p in perms}
            require(not any(x in lookup for x in orbit),'orbit overlap')
            n=len(sizes);sizes.append(len(orbit))
            for x in orbit:lookup[x]=n
        a=bytearray(r);i=len(a)-2
        while i>=0 and a[i]>=a[i+1]:i-=1
        if i<0:break
        j=len(a)-1
        while a[j]<=a[i]:j-=1
        a[i],a[j]=a[j],a[i];a[i+1:]=reversed(a[i+1:]);r=bytes(a)
    require(len(lookup)==369600 and Counter(sizes)==
            Counter({640:6,1440:6,1920:6,2880:8,5760:24,11520:16}),'orbit sizes')
    return lookup,sizes

def stripe_report(packed,cores,extra_edge_capacity,edges,bankstates):
    # Side 0 fixes AS and acts on BS; side 1 fixes BS and acts on AS.
    A,sa=palette_orbits(cores[1],AS);B,sb=palette_orbits(cores[0],BS)
    ai=lambda b:A[bytes(b[i-24] for i in AS)]
    bi=lambda b:B[bytes(b[i-24] for i in BS)]
    sectors=defaultdict(lambda:[set(),set()])
    for side,body in packed:
        if body[:12] not in edges:continue
        a,b=ai(body),bi(body)
        ua=bytes(body[i-24] for i in AS);wb=bytes(body[i-24] for i in BS)
        sectors[(body[:12],a,b)][side].add((ua,wb))
    # Each individual producer target belongs to exactly one side-0 stripe.
    # Count it once even when both banks supplied it. This is an upper
    # allowance on new coverage, so overlap with packed slices is harmless.
    def mul(a,b):return bytes(a[i] for i in b)
    back0={mul(solved,p)[:24]:bytes(p.index(i) for i in range(60)) for p in cores[0]}
    back1={mul(solved,p)[:24]:bytes(p.index(i) for i in range(60)) for p in cores[1]}
    require(len(back0)==len(back1)==11520,'corner indices')
    points=defaultdict(Counter);ownerpoints=[defaultdict(Counter) for _ in range(2)]
    for x in bankstates[0]|bankstates[1]:
        z=mul(x,back0[x[:24]])
        a=bytes(z[i] for i in AS);b=bytes(z[i] for i in BS)
        key=(x[24:36],A[a],B[b])
        points[key][a]+=1
        ownerpoints[0][key][(a,b)]+=1
        z=mul(x,back1[x[:24]])
        a=bytes(z[i] for i in AS);b=bytes(z[i] for i in BS)
        require((A[a],B[b])==key[1:],'sector invariance')
        ownerpoints[1][key][(a,b)]+=1
        sectors[key]  # Include sectors reached only by individual witnesses.
    failures=[];both=0;single=[];spectral_best=None;spectral_count=0
    stripe_cuts=['edge\tA_orbit\tB_orbit\tU\tW\tm\tA_capacity\tB_incidence\textra\tholes\n']
    spectral_cuts=['edge\tA_orbit\tB_orbit\towners\tA_selected\tB_selected\tA_capacity\tB_capacity\tjoint_lower\textra\tholes\n']
    for (edge,a,b),(left,right) in sorted(sectors.items()):
        u,w=sa[a],sb[b];g=11520
        require(g%u==0 and g%w==0,'incidence integral')
        # The stripe coordinate is a concrete AS row. Unseen rows have zero capacity.
        n=Counter(x for x,_ in left)
        require(all(v<=w for v in n.values()) and len(right)<=u*w,'owner counts')
        extra=points.get((edge,a,b),Counter())
        sc=spectral_cut(g,u*w,left,ownerpoints[0].get((edge,a,b),{}),
                        right,ownerpoints[1].get((edge,a,b),{}),extra_edge_capacity.get(edge,0))
        if sc[0]:
            spectral_count+=1
            holes,na,nb,ca,cb,low=sc
            spectral_cuts.append(f'{edge.hex()}\t{a}\t{b}\t{u*w}\t{na}\t{nb}\t{ca}\t{cb}\t{low}\t{extra_edge_capacity.get(edge,0)}\t{holes}\n')
            if spectral_best is None or sc[0]>spectral_best['missing_lower_bound']:
                spectral_best=dict(edge=edge.hex(),sector=[a,b],owners=u*w,
                    selected_A=na,selected_B=nb,capacity_A=ca,capacity_B=cb,
                    joint_population_lower=low,extra_edge_capacity=extra_edge_capacity.get(edge,0),
                    missing_lower_bound=holes)
        touched=set(n)|set(extra)
        require(len(touched)<=u,'stripe count')
        freq=Counter(n[x]*g+extra[x] for x in touched)
        if len(touched)<u:freq[0]+=u-len(touched)
        both+=bool(left and right)
        prefix=0;best=(0,0);best_cost=0;m=0
        least=min(freq)
        single_holes=max(0,g*w-least-len(right)*(g//u)
                         -extra_edge_capacity.get(edge,0))
        if single_holes:
            single.append(dict(edge=edge.hex(),sector=[a,b],u=u,w=w,
                side0_slices=len(left),side1_slices=len(right),
                least_stripe_capacity=least,extra_edge_capacity=extra_edge_capacity.get(edge,0),
                missing_lower_bound=single_holes,targets=g*w))
        # Between equal-capacity endpoints the bound is linear.
        for cap,multiplicity in sorted(freq.items()):
            m+=multiplicity;prefix+=cap*multiplicity
            # Extra inventories are charged in full to this cut even if they
            # belong to another sector or overlap the packed slices.
            holes=max(0,m*g*w-prefix-len(right)*(m*g//u)
                      -extra_edge_capacity.get(edge,0))
            if holes>best[0]:best=(holes,m);best_cost=prefix
        if best[0]:
            m=best[1]
            stripe_cuts.append(f'{edge.hex()}\t{a}\t{b}\t{u}\t{w}\t{m}\t{best_cost}\t{len(right)*(m*g//u)}\t{extra_edge_capacity.get(edge,0)}\t{best[0]}\n')
            failures.append(dict(edge=edge.hex(),sector=[a,b],u=u,w=w,
                side0_slices=len(left),side1_slices=len(right),
                failed_stripes=best[1],missing_lower_bound=best[0]))
    failures.sort(key=lambda x:(-x['missing_lower_bound'],x['edge'],x['sector']))
    single.sort(key=lambda x:(x['missing_lower_bound']/x['targets'],x['edge'],x['sector']))
    if single:
        v=single[0];edge=bytes.fromhex(v['edge']);a,b=v['sector']
        left=sectors[(edge,a,b)][0];n=Counter(x for x,_ in left);p=points[(edge,a,b)]
        v['stripe_row']=min(x for x,i in A.items() if i==a and n[x]*11520+p[x]==
                            v['least_stripe_capacity']).hex()
    packed_union=packed_union_counts(sectors,cores)
    dense,blobs=dense_stripes(sectors,cores,A,B,sa,sb,edges,bankstates)
    blobs['failed-stripes.tsv.gz']=gzip.compress(''.join(stripe_cuts).encode(),mtime=0)
    blobs['failed-spectral.tsv.gz']=gzip.compress(''.join(spectral_cuts).encode(),mtime=0)
    return dict(sectors_seen=len(sectors),sectors_with_both_sides=both,failed_cuts=len(failures),
                spectral_failed_sectors=spectral_count,spectral_largest_cut=spectral_best,
                spectral_assumption='Normalized fixed-sector incidence second singular value ≤ 1/5.',
                tightest_single_stripe=single[0] if single else None,
                largest_failed_cut=failures[0] if failures else None,
                packed_union=packed_union,dense=dense,scope='Packed symbolic slices, supplied individual witnesses, and full82/direct-review edge-wide allowances. Other catalogues can fill these holes.'),blobs

def packed_union_counts(sectors,cores):
    """Exact full-state union of packed slices on the selected free edges."""
    def mul(a,b):return bytes(a[i] for i in b)
    def inv(a):return bytes(a.index(i) for i in range(60))
    back={mul(solved,p)[:24]:inv(p) for p in cores[1]}
    ai={v:i for i,v in enumerate(AS)};bi={v:i for i,v in enumerate(BS)}
    transforms=[]
    for p in cores[0]:
        q=mul(p,back[mul(solved,p)[:24]])
        require(q[:36]==bytes(range(36)) and all(q[i] in ai for i in AS)
                and all(q[i] in bi for i in BS),'paired slice transport')
        transforms.append((tuple(ai[q[i]] for i in AS),tuple(bi[q[i]] for i in BS)))
    def overlap(left,right):
        return sum((bytes(a[i] for i in pa),bytes(b[i] for i in pb)) in right
                   for a,b in left for pa,pb in transforms)
    n0=n1=cross=0;control=False;positive_control=False
    for (edge,_,_),(left,right) in sorted(sectors.items()):
        n0+=len(left);n1+=len(right)
        if not left or not right:continue
        matches=overlap(left,right);cross+=matches
        if not control:
            # Independent direct expansion in full 60-site coordinates.
            l=set(sorted(left)[:2]);r=set(sorted(right)[:2])
            def expand(bases,side):
                states=set()
                for a,b in bases:
                    x=bytearray(solved);x[24:36]=edge
                    for i,v in zip(AS,a):x[i]=v
                    for i,v in zip(BS,b):x[i]=v
                    states.update(mul(x,p) for p in cores[side])
                return states
            x=expand(l,0);y=expand(r,1)
            require(len(x)==len(l)*11520 and len(y)==len(r)*11520
                    and len(x&y)==overlap(l,r),'expanded slice intersection')
            control=True
        if matches and not positive_control:
            l,r=next(((a,b),v) for a,b in sorted(left) for pa,pb in transforms
                     if (v:=(bytes(a[i] for i in pa),bytes(b[i] for i in pb))) in right)
            def expand_one(base,side):
                a,b=base;x=bytearray(solved);x[24:36]=edge
                for i,v in zip(AS,a):x[i]=v
                for i,v in zip(BS,b):x[i]=v
                return {mul(x,p) for p in cores[side]}
            require(len(expand_one(l,0)&expand_one(r,1))==overlap({l},{r})>0,
                    'positive expanded slice intersection')
            positive_control=True
    require(control and positive_control,'missing paired slice control')
    return dict(side0_slices=n0,side1_slices=n1,side0_positions=n0*11520,
                side1_positions=n1*11520,intersection=cross,
                union=(n0+n1)*11520-cross,expanded_control=True,positive_control=True,
                scope='Packed slices on the audited free edges only; excludes other inventories.')

def dense_stripes(sectors,cores,amap,bmap,asz,bsz,edges,bankstates):
    """Exact packed-only masks in independently chosen and occupied stripes."""
    def mul(a,b):return bytes(a[i] for i in b)
    def inv(a):return bytes(a.index(i) for i in range(60))
    aidx={v:i for i,v in enumerate(AS)};bidx={v:i for i,v in enumerate(BS)}
    ar=[[] for _ in asz];br=[[] for _ in bsz]
    for row,i in amap.items():ar[i].append(row)
    for row,i in bmap.items():br[i].append(row)
    for v in ar+br:v.sort()
    require(list(map(len,ar))==asz and list(map(len,br))==bsz,'palette members')
    back={mul(solved,p)[:24]:inv(p) for p in cores[1]}
    require(len(back)==11520,'corner transversals')
    forward={mul(solved,p)[:24]:(i,inv(p)) for i,p in enumerate(cores[0])}
    require(len(forward)==11520,'corner indexing')
    supplied=defaultdict(Counter)
    for state in bankstates[0]|bankstates[1]:
        if state[24:36] not in edges:continue
        z=mul(state,forward[state[:24]][1])
        a=bytes(z[i] for i in AS);b=bytes(z[i] for i in BS)
        supplied[(state[24:36],amap[a],bmap[b])][a]+=1
    transforms=[]
    for p in cores[0]:
        q=mul(p,back[mul(solved,p)[:24]])
        require(all(q[i] in aidx for i in AS) and all(q[i] in bidx for i in BS),
                'palette transport')
        transforms.append((tuple(aidx[q[i]] for i in AS),tuple(bidx[q[i]] for i in BS)))
    selections=[];blobs={}
    for shape in (640,11520):
        ai=asz.index(shape);bi=bsz.index(shape)
        blind=(min(edges),ai,bi)
        eligible=[k for k in sectors if asz[k[1]]==shape and bsz[k[2]]==shape]
        candidates=[]
        for key in eligible:
            left,right=sectors[key];n=Counter(a for a,_ in left)
            counts=supplied.get(key,{})
            for a in set(n)|set(counts)|{ar[key[1]][0]}:
                # Upper estimate only: overlaps are measured in the bitmap below.
                score=n[a]*11520+len(right)*(11520//shape)+counts.get(a,0)
                candidates.append((-score,key,a))
        _,occupied,occupied_row=min(candidates) if candidates else (0,blind,ar[ai][0])
        for label,key,u in [('blind',blind,ar[blind[1]][0]),
                            ('supplied',occupied,occupied_row)]:
            edge,ai,bi=key;left,right=sectors.get(key,(set(),set()))
            ws=br[bi];wi={w:i for i,w in enumerate(ws)}
            mask0=bytearray(shape*1440);mask1=bytearray(shape*1440)
            for a,w in left:
                if a==u:mask0[wi[w]*1440:(wi[w]+1)*1440]=b'\xff'*1440
            by_a=defaultdict(list)
            for a,w in right:by_a[a].append(w)
            hits=Counter()
            for t,(pa,pb) in enumerate(transforms):
                v=bytes(u[i] for i in pa)
                for w in by_a.get(v,()):
                    original=bytearray(12)
                    for i,j in enumerate(pb):original[j]=w[i]
                    z=wi[bytes(original)];k=z*1440+t//8;bit=1<<(t%8)
                    require(not mask1[k]&bit,'duplicate B incidence')
                    mask1[k]|=bit;hits[(v,w)]+=1
            require(all(n==11520//shape for n in hits.values()),'uniform incidence')
            require(sum(hits.values())==len(right)*(11520//shape),'B incidence total')
            x=int.from_bytes(mask0,'little');y=int.from_bytes(mask1,'little')
            # Plant a complete A stripe and one actual B owner. Its overlap
            # must equal the exact incidence, even when real masks are sparse.
            planted=(u,ws[0]);pa,pb=transforms[0]
            va=bytes(u[i] for i in pa);vb=bytes(ws[0][i] for i in pb)
            require(amap[va]==ai and bmap[vb]==bi,'planted sector')
            # Count this one B owner across all t and all possible W.
            n=0
            for aperm,bperm in transforms:
                if bytes(u[i] for i in aperm)!=va:continue
                orig=bytearray(12)
                for i,j in enumerate(bperm):orig[j]=vb[i]
                require(bytes(orig) in wi,'planted B incidence');n+=1
            require(n==11520//shape,'planted overlap')
            # Overlay actual producer witnesses in the same physical stripe.
            overlay=[bytearray(len(mask0)) for _ in range(2)]
            for j,states in enumerate(bankstates):
                for state in states:
                    if state[24:36]!=edge:continue
                    t,back0=forward[state[:24]]
                    z=mul(state,back0)
                    if bytes(z[i] for i in AS)!=u:continue
                    w=bytes(z[i] for i in BS)
                    if w not in wi:continue
                    k=wi[w]*1440+t//8;overlay[j][k]|=1<<(t%8)
            c,d=(int.from_bytes(v,'little') for v in overlay)
            # Deliberately repeat the full physical overlay as a high-overlap control.
            require(((x|y|c|d|c|d)==(d|c|y|x)),'dense repeated merge')
            name=f'dense-{shape}-{label}'
            blobs[name+'-side0.bin.gz']=gzip.compress(bytes(mask0),mtime=0)
            blobs[name+'-side1.bin.gz']=gzip.compress(bytes(mask1),mtime=0)
            for j,v in enumerate(overlay):
                blobs[name+f'-producer{j}.bin.gz']=gzip.compress(bytes(v),mtime=0)
            selections.append(dict(name=name,edge=edge.hex(),sector=[ai,bi],
                stripe_row=u.hex(),targets=shape*11520,bytes=len(mask0),
                side0=x.bit_count(),side1=y.bit_count(),overlap=(x&y).bit_count(),
                union=(x|y).bit_count(),repeat_gain=0,planted_overlap=n,
                producer=[c.bit_count(),d.bit_count()],producer_overlap=(c&d).bit_count(),
                producer_fresh_vs_packed=((c|d)&~(x|y)).bit_count(),
                mask_sha256=[sha(mask0),sha(mask1)]))
    return selections,blobs

def controls(can,packed_root):
    # A nonfree edge must be canonicalized with the full stabilizer.
    found=None
    for w in [(),(0,),(0,1),(0,1,2),(0,3,5,8)]:
        x=play(solved,w)
        k,_=can.key(x)
        images=[bytes(get(k)).translate(c) for get,c in can.edge]
        if images.count(k[24:36])>1:
            found=(x,w,k,images.count(k[24:36]));break
    require(found is not None,'nonfree control')
    x,w,k,h=found
    keys=set();raw=set()
    for g in range(576):
        y=can.apply(x,g);p,_=can.group[g];v=rename(p,undo(w))
        check(y,tuple(v))
        key,_=can.key(y);require(key==k,'nonfree orbit')
        keys.add(key);raw.add(y)
    require(len(keys)==1 and len(raw)>1,'nonfree collapse')
    # A deliberately repeated real witness must add no target or change the best receipt.
    s=play(solved,(0,1,2));v=tuple(undo((0,1,2)));check(s,v)
    def reduce(seq):
        d={}
        for x,w,src in seq:
            k,g=can.key(x);q=tuple(rename(can.group[g][0],w))
            check(k,q);v=(len(q),q,src)
            d[k]=min(d.get(k,v),v)
        return d
    a=(s,v,1);b=(can.apply(s,1),tuple(rename(can.group[1][0],v)),2)
    require(reduce([a,b,a])==reduce([b,a,b])==reduce([a,b]),'overlap merge')
    # Independent positive packed controls are formed by physical multiplication.
    root,core,trit,home=packed_root
    rng=Random(230031);queries=[]
    swap=next(i for i,(p,_) in enumerate(can.group)
              if {m%8 for m in rename(p,FACES_A)}==set(FACES_B))
    for j in range(32):
        y=play(root[rng.randrange(len(root))],())
        # Right action is composition of the two site permutations on a state.
        def mul(a,b):return bytes(a[i] for i in b)
        y=mul(y,trit[rng.randrange(81)])
        if j%2:
            y=can.apply(y,swap)
            y=mul(y,core[0][rng.randrange(11520)])
        else:
            y=mul(y,core[1][rng.randrange(11520)])
        key,_=can.key(y);queries.append(key)
    return dict(nonfree_edge_stabilizer=h,nonfree_raw_images=len(raw),
                nonfree_canonical_keys=len(keys),repeated_witness_zero_gain=True),queries

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=D)
    p.add_argument('--pairs',type=Path,help='directory containing frozen pair-XX folders')
    p.add_argument('--require-all',action='store_true',help='require all 48 planned pairs')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();check_manifest(a.data);require(not a.output.exists(),'fresh output')
    plan=json.loads((a.data/'repeat-plan.json').read_text())
    can=Canonical();corners=sorted(corner_tree());require(len(corners)==11520,'corners')
    with tempfile.TemporaryDirectory() as td:
        td=Path(td)
        with tarfile.open(a.data/'packed-input.tar.gz','r:gz') as t:
            names=t.getnames();require(set(names)==set(check_manifest(a.data)['packed_members']),'archive names')
            for name in names:
                b=t.extractfile(name).read()
                require(sha(b)==check_manifest(a.data)['packed_members'][name],'archive digest')
                (td/name).write_bytes(b)
        core=[chunks((td/f'core{j}').read_bytes(),60) for j in range(2)]
        ctl,positive=controls(can,(chunks((td/'roots').read_bytes(),60),core,
                                  chunks((td/'trit1').read_bytes(),60),(td/'home').read_bytes()))
        direct=set()
        for row in rows(b'key\tstate\tsolution\n'+unzip(a.data/'direct.tsv.gz')):
            s=bytes.fromhex(row['state']);k,_=can.key(s);direct.add(k)
        require(len(direct)==11446,'direct canonical count')
        extra=Counter(x[24:36] for x in direct)
        for b in chunks((td/'full82').read_bytes(),36):extra[b[:12]]+=11520
        pairs=[(0,regression(a.data))]
        if a.pairs:
            pairs=[]
            for folder in sorted(a.pairs.glob('pair-*')):
                if folder.is_dir():
                    rec=pair_data(folder);pairs.append((rec[0]['pair'],rec))
            require(pairs and len({i for i,_ in pairs})==len(pairs),'pair IDs')
        require(all(0<=i<len(plan) for i,_ in pairs),'pair range')
        if a.require_all:require({i for i,_ in pairs}==set(range(48)),'incomplete plan')
        allstates=[];summaries=[];seen_edges=set();masks_all=[];bankstates=[set(),set()]
        for i,(meta,bodies,provided,raw) in pairs:
            edge=bytes.fromhex(plan[i][3])
            require(meta['edge']==plan[i][0] and meta['jobs']==plan[i][1] and
                    edge not in seen_edges and len(bodies)==len(set(bodies))==4096,'pair identity')
            seen_edges.add(edge)
            probe=solved[:24]+edge+solved[36:]
            imgs=[bytes(get(probe)).translate(c) for get,c in can.edge]
            require(min(imgs)==edge and imgs.count(edge)==1,'free canonical edge')
            for b in bodies:
                require(b[:12]==edge and parity(b[:12])==0 and all(
                    sorted(b[j-24] for j in sites)==sorted(solved[j] for j in sites)
                    for sites in (AS,BS)),'legal body')
            masks=[bytearray(4096*1440) for _ in range(2)];per=[set(),set()]
            for row in rows(raw):
                b,c,j=map(int,(row['body'],row['corner'],row['bank']))
                require(0<=b<4096 and 0<=c<11520 and j in (0,1),'coordinate')
                s=corners[c]+bodies[b];w=tuple(int(m,16) for m in row['solution'])
                require(s.hex()==row['position'] and len(w)==int(row['length']) and
                        int(row['source'])==plan[i][1][j][0],'receipt provenance')
                check(s,w)
                k=b*1440+c//8;bit=1<<(c%8)
                require(not masks[j][k]&bit,'duplicate bank key')
                masks[j][k]|=bit;per[j].add(s)
            if provided is not None:require([bytes(x) for x in masks]==provided,'mask replay')
            integers=[int.from_bytes(x,'little') for x in masks]
            def merge(order):
                z=0;gain=[]
                for j in order:
                    gain.append((integers[j]&~z).bit_count());z|=integers[j]
                return z.to_bytes(4096*1440,'little'),gain
            x,g=merge((0,1,0));y,h=merge((1,0,1))
            require(x==y and g[-1]==h[-1]==0,'merge laws')
            _,repeat_gain=merge((0,0))
            require(repeat_gain[1]==0,'high-overlap repeated bank')
            union=per[0]|per[1];require(len(union)==sum(g),'union count')
            if 'bank' in meta:
                require(meta['bank']==list(map(len,per)) and meta['overlap']==len(per[0]&per[1])
                        and meta['union']==len(union),'producer report counts')
            for j in range(2):bankstates[j].update(per[j])
            summaries.append(dict(pair=i,edge=meta['edge'],bank=list(map(len,per)),
                overlap=len(per[0]&per[1]),union=len(union),forward=g,reverse=h,
                mask_sha256=sha(x),source_sha256=sha(raw)))
            allstates.extend(sorted(union));masks_all.append((i,len(union)))
        require(len(allstates)==len(set(allstates)),'cross-edge ownership')
        probes=[solved[:24]+bytes.fromhex(p[3])+solved[36:] for p in plan]
        (td/'queries').write_bytes(b''.join(allstates+positive+probes))
        exe=td/'baseline'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_name('global_checker_stripe_baseline.cpp')),'-o',str(exe)],check=True)
        subprocess.run([str(exe),str(td),str(td/'queries'),str(td/'flags')],check=True)
        flags=[tuple(map(int,l.split())) for l in (td/'flags').read_text().splitlines()]
        require(len(flags)==len(allstates)+len(positive)+len(probes) and
                all(a or b for _,a,b,_ in flags[len(allstates):len(allstates)+len(positive)]),
                'packed positive controls')
        packed=[(b[0],b[1:]) for b in chunks((td/'flags.packed').read_bytes(),37)]
        counts=Counter();out=[]
        for k,(s,(_,p0,p1,f)) in enumerate(zip(allstates,flags)):
            d=int(s in direct);counts[(p0,p1,f,d)]+=1
            if not (p0 or p1 or f or d):out.append(s)
        stripes,blobs=stripe_report(packed,core,extra,{bytes.fromhex(p[3]) for p in plan},bankstates)
        fresh_packed=sum(n for (p0,p1,_,_),n in counts.items() if not (p0 or p1))
        stripes['packed_union']['producer_fresh']=fresh_packed
        stripes['packed_union']['with_producer']=stripes['packed_union']['union']+fresh_packed
        allowance=sum(extra.get(edge,0) for edge in seen_edges)
        stripes['packed_union']['full82_direct_edge_allowance']=allowance
        stripes['packed_union']['with_frozen_inventory_exact']=(
            stripes['packed_union']['with_producer'] if allowance==0 else None)
        report=dict(planned_pairs=len(plan),audited_pairs=len(pairs),pairs=summaries,
            states=len(allstates),baseline_hit_patterns=
            {','.join(map(str,k)):v for k,v in sorted(counts.items())},
            novel_vs_frozen=len(out),controls=ctl,packed_positive_controls=len(positive),
            stripe=stripes,
            scope='Exact union of supplied witnesses vs frozen packed, full82 and direct review baselines only; other inventories may overlap.')
        a.output.mkdir(parents=True)
        for name,b in blobs.items():(a.output/name).write_bytes(b)
        (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        (a.output/'novel.tsv.gz').write_bytes(gzip.compress(''.join(s.hex()+'\n' for s in out).encode(),mtime=0))
        print(json.dumps({k:v for k,v in report.items() if k!='pairs'},indent=2))
if __name__=='__main__':main()
