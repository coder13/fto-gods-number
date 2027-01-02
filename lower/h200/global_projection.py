"""Count and emit fixed-side jobs for a nested edge cover. All lengths are turn counts."""
from collections import Counter
from functools import cache
from hashlib import sha256
import argparse
import json
from pathlib import Path
import sys

from global_pair_types import ACTIONS, CODES, HERE, SIDES, load
from model import moves, require
from pair_minimum import write_actions
from palette_census import fixed, partitions
from body_census import cycles


@cache
def perms(H,side):
    # Do not quotient a pinned face class by an exchange of both classes.
    s=SIDES[side]
    return tuple(tuple(s.index(ACTIONS[g][0][i]) for i in s) for g in H if not CODES[g])


@cache
def cost(H,side):
    stabilizer=perms(H,side)
    total=sum(fixed(tuple(map(len,cycles(p,set(range(12)))))) for p in stabilizer)
    require(total%len(stabilizer)==0,'non-integral fixed-side count')
    return total//len(stabilizer)


def choose(e,data):
    f,H,g=data[e]
    return min((cost(data[x][1],s),x,s) for x in (e,f) for s in (0,1))


def image(part,p):
    return tuple(sorted(tuple(sorted(p[i] for i in t)) for t in part))


def roots(H,side):
    # First appearance numbering in the 12 selected sites in ascending order.
    seen=set()
    for part in partitions(tuple(range(12))):
        if part in seen:continue
        seen.update(image(part,p) for p in perms(H,side))
        names=[None]*12
        for j,t in enumerate(part):
            for i in t:names[i]=str(j)
        yield ''.join(names)
    require(len(seen)==15400,'partition coverage')


def check_roots(H,side):
    names=set(roots(H,side))
    require(len(names)==cost(H,side),'Burnside count differs from enumeration')


def read_plan(path,data):
    pairs=[bytes.fromhex(t) for t in path.read_text().splitlines()]
    require(len(pairs)==len(set(pairs)) and all(e in data and e<=data[e][0] for e in pairs),
            'invalid inverse pair')
    return set(pairs)


def edge_text(x):
    return ''.join(format(j,'x') for j in x)


def jobs(pairs,data):
    for e in sorted(pairs):
        n,x,s=choose(e,data)
        yield e,x,s,n


def probe(path,k):
    total=Counter()
    detail={}
    unions={}
    for row in path.read_text().splitlines():
        if not row.startswith(('rows ','families ')):
            label,*fields=row.split()
            require(label not in unions and len(fields)==4,'invalid union')
            unions[label]=dict(zip(('touched','complete','mod_rotations','orbits'),map(int,fields)))
            continue
        tag,i,stay,*tail=row.split()
        if int(i)!=k:continue
        if tag=='families':
            a,b=map(int,tail)
            total['fully_recovered_families']+=a
            total['families_with_missing_evidence']+=b
        else:
            require(tag=='rows','unknown record')
            n,hits,count=map(int,tail)
            require(k<=n<=17 and 0<=hits<=n,'invalid route histogram')
            for c in (total,detail.setdefault((int(stay),n),Counter())):
                c['rows']+=count
                c['joint_misses']+=count*(hits==0)
                c['available_routes']+=n*count
                c['hits']+=hits*count
    # A diagnostic only. This estimate is deliberately never used to
    # infer a success, a distance, or the cost of a full campaign.
    total['iid_miss_estimate_stratified']=sum(c['rows']*(1-c['hits']/c['available_routes'])**n
                                             for (_,n),c in detail.items())
    require(total['rows']==1448*11520 and
            total['fully_recovered_families']+total['families_with_missing_evidence']==1448,
            'wrong catalogue size')
    base=unions['base']
    sample=unions[f'sample{k}']
    full=unions[f'full{k}']
    require(list(base.values())==[1448,1448,100961280,2188216] and
            sample['complete']==total['fully_recovered_families'] and
            all(sample[j]<=base[j] and sample[j]<=full[j] for j in base),'invalid replay')
    return dict(total,sample_union=sample,all_evidence_union=full,
                sample_missing_orbits=base['orbits']-sample['orbits'],
                sample_missing_mod_rotations=base['mod_rotations']-sample['mod_rotations'])


def report(folder,data,verify=False):
    require(len(data)==416888 and all(data[t][0]==e for e,(t,_,_) in data.items()),'edge census')
    previous=set()
    prior_miss=1448*11520
    out={}
    tested=set()
    for line in (folder/'counts').read_text().splitlines():
        k,num,edges,*hist=map(int,line.split())
        pairs=read_plan(folder/f'pairs{k}.txt',data)
        require(len(hist)==18 and sum(hist)==416888 and sum(hist[:k])==0 and len(pairs)==num
                and sum(1+(data[e][0]!=e) for e in pairs)==edges and previous<=pairs,'edge cover')
        by_side=[Counter(edges=0,jobs=0,edges_with_swapping_symmetry=0) for _ in range(2)]
        counts=Counter()
        digest=sha256()
        for e,x,s,n in jobs(pairs,data):
            H=data[x][1]
            if verify and (H,s) not in tested:
                check_roots(H,s)
                tested.add((H,s))
            by_side[s].update(edges=1,jobs=n,edges_with_swapping_symmetry=int(any(CODES[g] for g in H)))
            counts[n]+=1
            digest.update(f'{edge_text(x)}\t{s}\t{n}\n'.encode())
        roots_count=sum(row['jobs'] for row in by_side)
        test=probe(folder/'all.tsv',k)
        require(test['joint_misses']<=prior_miss,'lost a prior route')
        out[k]=dict(inverse_pairs=num,selected_edge_classes=edges,new_inverse_pairs=num-len(previous),
            edge_classes_by_available_moves_including_identity=hist,scan_side=by_side,
            edges_by_projected_jobs=dict(sorted(counts.items())),job_list_sha256=digest.hexdigest(),
            jobs=roots_count,raw_patterns_per_job=15400,raw_templates=roots_count*15400,
            ms_per_job_before_residuals=720*3600000/roots_count,archived_evidence=test)
        prior_miss=test['joint_misses']
        previous=pairs
    require(list(out)==[1,2,3,4],'expected four levels')
    census=json.loads((HERE/'results/global-workload.json').read_text())
    remaining=census['unknown_state_orbits']
    hits=(remaining+33)//34
    return dict(levels=out,unknown_orbits=remaining,
                minimum_paired_hits_one_turn=hits,
                minimum_paired_hits_per_second_one_turn=hits/2592000)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model',action='store_true')
    p.add_argument('--edges',type=Path)
    p.add_argument('--folder',type=Path)
    p.add_argument('--verify-roots',action='store_true')
    p.add_argument('--jobs',type=int,choices=range(1,5))
    p.add_argument('--expand',help='emit roots for the specified 12-digit scan edge under --jobs')
    a=p.parse_args()
    if a.model:
        write_actions(sys.stdout)
        for m in moves:print(*(i-24 for i in m[24:36]))
        return
    data={e:(t,h,g) for e,t,h,g in load(a.edges)}
    if a.jobs:
        pairs=read_plan(a.folder/f'pairs{a.jobs}.txt',data)
        for e,x,s,n in jobs(pairs,data):
            raw=edge_text(x)
            if a.expand:
                if raw!=a.expand:continue
                for r in roots(data[x][1],s):
                    print(raw+r+'000111222333',s,sep='\t')
                return
            print(raw,s,n,sep='\t')
        require(not a.expand,'unselected edge')
    else:print(json.dumps(report(a.folder,data,a.verify_roots),indent=2))


if __name__=='__main__':main()
