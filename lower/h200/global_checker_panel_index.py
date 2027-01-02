"""Factor the complete list of full-state FTO classes of stabilizer order at least four."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from functools import cache
from hashlib import sha256
import json
from operator import itemgetter
from pathlib import Path

from global_checker_panels import (GROUP,HOME,ROOT,PROJ,INVERSE,centres,coupling,distribution,
                                    edges,representative,require)
from global_checker_strata import ledger
from global_checker_panel_positive import banks
from symmetry_census import PALETTE,fixed_rows,lattice,invert,corners


@cache
def act(i,start,end):
    p,c=GROUP[i]
    get=itemgetter(*(j-start for j in p[start:end]))
    table=c+bytes(196)
    return lambda x: bytes(get(x)).translate(table)


def patterns(k):
    """Generate balanced fixed rows by filling one orbit of slots at a time."""
    left=set(range(36,60))
    choices=[]
    while left:
        j=min(left)
        images=[(GROUP[i][0][j],GROUP[i][1]) for i in k]
        left.difference_update(x for x,c in images)
        part=[]
        for col in PALETTE[j]:
            v={x:c.index(col) for x,c in images}
            if all(v[x] in PALETTE[x] and c[v[x]]==col for x,c in images):
                part.append(sorted(v.items()))
        choices.append(part)
    row=bytearray(60)
    used=bytearray(44)
    def fill(i):
        if i==len(choices):
            yield bytes(row[36:])
            return
        for assignments in choices[i]:
            for s,v in assignments:
                row[s]=v
                used[v]+=1
            if max(used)<=3:
                yield from fill(i+1)
            for s,v in assignments:
                used[v]-=1
    yield from fill(0)


def templates(result):
    # Visit supergroups first. The first group producing a row must be
    # its exact stabilizer, since the whole stabilizer is in the list.
    owners={}
    for k in lattice(HOME):
        if len(k)<4: continue
        rows=set(patterns(k))
        require(len(rows)==centres(k),'fixed pattern count')
        for x in rows:
            require(k<=owners.setdefault(x,k),'inconsistent stabilizer')
    expected=sum(v*(48//k) for k,v in result['patterns'].items() if k>=4)
    require(len(owners)==expected,'pattern population')
    return owners


def bases(large):
    result=defaultdict(list)
    for h,edges_h in large.items():
        points=set()
        for k in lattice(h):
            if len(k)>=4:
                points.update(frozenset.intersection(*(fixed_rows(a) for a in k)))
        seen=set()
        for x in sorted(points):
            if x in seen: continue
            images={a:act(a,0,24)(x) for a in h}
            j=frozenset(PROJ[a] for a,y in images.items() if x==y)
            orbit=set(images.values())
            require(min(orbit)==x and len(orbit)*len(j)==len(h) and orbit<=points,'corner orbit')
            seen.update(orbit)
            key,g=representative(j)
            result[key].extend((x+e,INVERSE[g]) for e in edges_h)
        require(seen==points,'corner set')
    return result


def packages(large,rows):
    """Each package is a Cartesian product. Different packages are disjoint."""
    for j,v in sorted(bases(large).items(),key=lambda z:sorted(z[0])):
        block=[]
        ops=[act(a,36,60) for a in j]
        for x,k in rows.items():
            order=len(j&k)
            if order<4: continue
            if all(x<=op(x) for op in ops):
                block.append((order,len(k),x))
        yield j,sorted(v),sorted(block)


def image_table(large,done):
    """The canonical edge row is the first part of a canonical body."""
    edge_groups={e:h for h,es in large.items() for e in es}
    images=defaultdict(set)
    for b in done:
        e,r=b[:12],b[12:]
        if e in edge_groups:
            orbit={act(i,36,60)(r) for i in edge_groups[e]}
            require(min(orbit)==r and not (images[e]&orbit),'body alignment')
            images[e].update(orbit)
    return images,edge_groups


def receipts():
    extra=defaultdict(dict)
    totals=Counter()
    claimed={bytes.fromhex(x):int(h) for h,x,w in
             (line.split() for line in (ROOT/'global-checker-panel-solutions.tsv').read_text().splitlines())}
    for i,bank in enumerate(banks(),1):
        seen=set()
        for s in bank:
            images={act(a,0,60)(s) for a in range(len(GROUP))}
            require(len(images)<=144 and 576%len(images)==0,'outside order threshold')
            if i==5:
                require(len(images)*claimed[s]==576,'incorrect edited order')
            key=min(images)
            require(key not in seen,'duplicate award in bank')
            seen.add(key)
            totals[i]+=1
            for x in images:
                group=extra[x[:36]]
                group[x[36:]]=group.get(x[36:],0)|(1<<i)
    return extra,totals


def full_credit(done,snapshot,backed,earlier):
    # Count all corner orbits in the completed bodies, including orders
    # below four. The other inputs are restricted to the symmetric index.
    by_edge=defaultdict(list)
    for x in done:
        by_edge[x[:12]].append(x[12:])
    hist=Counter()
    for e,entries in by_edge.items():
        h=[i for i in range(len(GROUP)) if act(i,24,36)(e)==e]
        hist.update(frozenset(i for i in h if act(i,36,60)(r)==r) for r in entries)
    numerators=Counter()
    for h,n in hist.items():
        for k,m in invert(h,corners).items():
            numerators[len(k)]+=n*m*(576//len(h))*len(k)
    require(all(n%576==0 for n in numerators.values()),'nonintegral family contribution')
    prior=Counter({k:n//576 for k,n in numerators.items() if n})
    require(sum(v*(48//k) for k,v in prior.items())==snapshot['positions_in_completed_families']
            and {k:n for k,n in prior.items() if k>=4}==earlier,'full ledger mass')
    union=prior+(backed-earlier)
    return dict(family_classes=sum(prior.values()),union_classes=sum(union.values()),
                union_positions=sum(n*(48//k) for k,n in union.items()),
                union_by_order=dict(sorted(union.items())))


def audit(result,large,lift,output=None):
    rows=templates(result)
    done,snapshot=ledger(None)
    images,groups=image_table(large,done)
    if output: output.mkdir(exist_ok=False,parents=True)
    counts,earlier,bcount=Counter(),Counter(),Counter()
    raw=sha256()
    masks=sha256()
    extra,expected_banks=receipts()
    provenance=Counter()
    shared=defaultdict(list)
    independent=0
    total_rows=0
    for number,(j,v,block) in enumerate(packages(large,rows)):
        flags=bytearray()
        bcount[len(j)]+=len(v)
        total_rows+=len(block)
        shared[len(j)].append([len(v),len(block)])
        if output:
            (output/f'{number}.bases').write_text(''.join(x.hex()+'\t'+lift[x[:24]].hex()+
                                                          '\t'+str(g)+'\n' for x,g in v))
            (output/f'{number}.rows').write_text(''.join(f'{h}\t{a}\t{r.hex()}\n' for h,a,r in block))
        for h,a,r in block:
            counts[a,h]+=len(v)
        u,=[u for u in result['products'] if u['subgroup']==sorted(j)]
        require(u['bases']==len(v) and Counter(h for h,_,_ in block)==
                {k:n for k,n in u['columns'].items() if k>=4},'product shape')
        for x,g in v:
            y,e=x[:24],x[24:]
            # Undo the change of coordinates used to share conjugate
            # subgroups, then restore the original visible corner action.
            p,c=GROUP[g]
            perm=itemgetter(*(p[i+36]-36 for i in lift[y]))
            labels=c+bytes(196)
            old=images[e]
            hits=extra.get(x,{})
            for n,(h,a,r) in enumerate(block):
                z=bytes(perm(r)).translate(labels)
                raw.update(x+z)
                if z in old:
                    earlier[h]+=1
                mask=int(z in old)|hits.get(z,0)
                flags.append(mask)
                if mask:
                    provenance[h,mask]+=1
                if n in (0,len(block)//2,len(block)-1) or n%256==7:
                    # Recompute the true stabilizer by fixing the physical edge
                    # and acting on the unnormalized rows, without PROJ.
                    direct=sum(act(b,0,24)(y)==y and act(b,36,60)(z)==z for b in groups[e])
                    require(direct==h,'full stabilizer')
                    independent+=1
        masks.update(flags)
        if output:
            (output/f'{number}.evidence').write_bytes(flags)
    require(bcount=={k:n for k,n in result['edge_corner_bases'].items() if k>=4},'base census')
    require(counts=={(a,h):n for a,r in result['full_classes'].items()
                     for h,n in r.items() if h>=4},'full census')
    expected=Counter()
    for e,h in groups.items():
        for r in images[e]:
            k=frozenset(i for i in h if act(i,36,60)(r)==r)
            if len(k)<4 or r!=min(act(i,36,60)(r) for i in h): continue
            # Count the covered corner classes directly in this named body.
            numerators=Counter()
            for u,m in invert(k,corners).items():
                if len(u)>=4: numerators[len(u)]+=m*len(u)
            for order,n in numerators.items():
                require(n%len(k)==0,'covered orbit')
                expected[order]+=n//len(k)
    require(earlier==expected,'separate body count')
    for i,n in expected_banks.items():
        require(sum(v for (_,m),v in provenance.items() if m&(1<<i))==n,'lost receipt')
    # The two normalized rows are disjoint. Both route lists, the
    # shortlist replies and the edited solutions omit completed bodies.
    require(all(not (m&(4|8|16|32) and m&1) and not (m&16 and m&(4|8)) and
                not (m&4 and m&8) for h,m in provenance),
            'overlapping double-centre sources')
    total=Counter()
    backed=Counter()
    for (h,m),v in provenance.items(): backed[h]+=v
    for (a,h),n in counts.items(): total[h]+=n
    return dict(snapshot=snapshot['keys_sha256'],explicit_sources=full_credit(done,snapshot,backed,earlier),
                patterns=len(rows),bases=sum(bcount.values()),
                packages=sum(map(len,shared.values())),stored_rows=total_rows,
                products={k:sorted(v) for k,v in sorted(shared.items())},
                checked_stabilizers=independent,full_class_count=sum(total.values()),
                full_states_sha256=raw.hexdigest(),classes=dict(sorted(total.items())),
                in_complete_families=dict(sorted(earlier.items())),
                outside_complete_families=dict(sorted((total-earlier).items())),
                flags_sha256=masks.hexdigest(),
                masks=[[h,m,n] for (h,m),n in sorted(provenance.items())],
                outside_all_inputs=dict(sorted((total-backed).items())))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--export',type=Path)
    p.add_argument('--save',action='store_true')
    opts=p.parse_args()
    lift=coupling()
    counts,large=edges()
    result=distribution(counts)
    data=json.dumps(audit(result,large,lift,opts.export),indent=2)+'\n'
    out=ROOT/'global-checker-panel-index.json'
    print(data,end='')
    if opts.save:
        out.write_text(data)
    else:
        require(out.read_text()==data,'different index')
