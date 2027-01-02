"""Replay the arithmetic and cross-check independent 11+12 screens.

This verifies the saved tables against one another. Rebuilding the full
native census from the move model is a separate step in the research note.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from struct import iter_unpack

ROOT = Path(__file__).resolve().parent / 'results'
PATTERNS = 15400**2
N = 48*239500800*11520
TOTAL = N*PATTERNS
normal = [1,16,208]
for _ in range(3,13):
    normal.append(12*(normal[-1]+normal[-2]))
W = sum(normal)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_native(path, sample, k, limit, omitted):
    """Check all ceiling records independently of C++ selection/sorting."""
    chosen = set(list(sample)[:k])
    unexamined = (-1,0)
    low = None
    mass = total = raw = cap = ninth = four = 0
    seen = bytearray((PATTERNS+7)//8)
    matched = set()
    for record in iter_unpack('<8I',path.read_bytes()):
        p,m,r,f,u,v,n,d = record
        require(p<PATTERNS and m>0 and 48%m==0 and d<=10,'native orbit')
        flag = 1 << (p%8)
        require(not seen[p//8]&flag, 'native repeated key')
        seen[p//8] |= flag
        ceiling = min(r,u,v)
        require(ceiling>=n and (n>0)==(d<=9),'native bound')
        mass+=m
        raw+=m*r
        cap+=m*ceiling
        ninth+=m*n
        four+=m*f
        score = m*ceiling*(W+PATTERNS//4*f)
        if p in sample:
            require(sample[p]==record,'native row')
            matched.add(p)
        if p in chosen:
            key = (score,-total)
            if low is None or key<low:
                low = key
        elif score>unexamined[0]:
            unexamined = (score,p)
            high = (score,-total)
        total+=1
    require(total==4946728 and mass==PATTERNS and matched==set(sample),'native totals')
    require(raw==sum(normal[:12]) and cap==2270558633549 and ninth==13270539797 and
            four==4*W,'native path totals')
    require(unexamined==(limit,omitted) and low>high,'native cut')


def report(root=ROOT, native=None):
    digest = {}

    def read(name):
        b = (root / ('global-frontier-'+name)).read_bytes()
        digest[name] = sha256(b).hexdigest()
        return b.decode()

    def rows(name):
        return [list(map(int,line.split())) for line in read(name+'.tsv').splitlines()]

    gates = json.loads(read('gates.json'))
    require(gates['required_per_pair']==N and gates['all_positions']==TOTAL,'puzzle size')
    audit = rows('radius-audit')
    require([r[0] for r in audit]==list(range(10)), 'radius levels')
    require([r[2] for r in audit]==[1,17,225,2913,37665,486001,6258361,80458647,
                                    1033314037,13270539797], 'position totals')
    require(all(orbits<=n-(audit[d-1][2] if d else 0)<=48*orbits
                for d,orbits,n in audit), 'spatial mass')
    prior = dict(rows('distinct'))
    require(len(prior)==256 and digest['distinct.tsv']==gates['sha256']['distinct'],'old controls')
    header,*data = read('rank.tsv').splitlines()
    label,k,limit,omitted = header.split()
    k,limit,omitted = map(int,[k,limit,omitted])
    require(label=='limit' and k==4096 and len(data)==k+1,'rank list')
    records = {}
    sample = {}
    previous = None
    for j,line in enumerate(data):
        p,m,raw,f,u8,u9,n9,d,n = map(int,line.split())
        require(0<=p<PATTERNS and p not in records and m>=1 and 48%m==0, 'bad orbit')
        require(0<=n9<=n<=min(raw,u8,u9) and n>0 and 0<=d<=10 and 0<=f<=W,
                'bad count or distance')
        factor = m*(W+PATTERNS//4*f)
        cap = factor*min(raw,u8,u9)
        if j<k:
            require(cap>=limit and (previous is None or previous>=cap)
                    and p!=omitted,'cap ordering')
            previous = cap
        else:
            require(cap<=limit and p in prior,'extra control')
        records[p] = (n*factor,m*n,m*n*f,n)
        sample[p] = (p,m,raw,f,u8,u9,n9,d)
    if native:
        check_native(native,sample,k,limit,omitted)
    require(all(p in records and records[p][-1]==n for p,n in prior.items()),'6+5 controls')
    require(sum(records[p][1] for p in prior)==
            gates['after_deduplication']['256']['distinct_prefixes'], 'old mass')

    over = [s-limit for s,_,_,_ in records.values() if s>limit]
    need = 2*TOTAL
    necessary = (need-sum(over)+limit-1)//limit
    require((necessary-1)*limit+sum(over)<need<=necessary*limit+sum(over),'integer threshold')
    require((necessary,limit,sum(over))==(970,64551929885019302112,229116821749983124560),
            'Lean premises')
    order = sorted(records,key=lambda p:(-records[p][0],p))
    sums = [(0,0)]
    for p in order:
        _,a,b,_ = records[p]
        x,y = sums[-1]
        sums.append((a+x,b+y))

    threshold,passed = rows('threshold')
    weak,mass,j,prev,now = threshold
    require(0<mass<=48 and 48%mass==0 and prev<N<=now and passed[0]==j
            and passed[3]==weak and passed[5]==now and passed[6:]==[0,0], 'threshold')
    checks = rows('plans')
    require([r[0] for r in checks]==[256,1536,4096], 'plans')
    results = {}
    for k1,a,b,p,d,lo,blocked,loss in sorted(checks+[passed]):
        n,rare = sums[k1]
        require((n*W,rare)==(a,b) and 0<=p<PATTERNS and 0<=d<=10,'forward/reverse')
        require(a>=lo*PATTERNS and 0<=blocked<=PATTERNS and
                (blocked==0)==(lo>=N)==(loss==0) and loss>=TOTAL-a and
                blocked<=loss<=blocked*max(N-lo,0),'mass deficit')
        results[k1] = dict(distinct_prefixes=n,paths=a,four_paths=b,minimum=lo,
                           weakest=p,deficient_pairs=blocked,missing_at_least=loss,
                           max_coverage_percent=100*(TOTAL-loss)/TOTAL)

    axis = rows('axis')
    require(len(axis)==2048 and [x[0] for x in axis]==list(range(1,2049)), 'axis length')
    snapshots = {}
    for i,p,a,b,x,y in axis:
        require(order[i-1]==p and sums[i][0]*W==a and 0<=x<=a and 0<=y<=b, 'axis mass')
        if i in results:
            require(results[i]['weakest']==weak and results[i]['minimum']==b, 'weak orbit')
        if i in (j-1,j):
            require(b==(prev if i==j-1 else now),'reverse crossing')
        if i in (256,j,1536,2048):
            snapshots[i] = dict(before=a,after=x,saved_percent=100*(a-x)/a,
                                weak_before=b,weak_after=y,weak_shortfall=max(0,N-y))
    first = next((i for i,_,_,_,_,y in axis if y>=N),None)
    last_fail = max(i for i,_,_,_,_,y in axis if y<N)
    [full] = rows('axis-all')
    rank,n,grids,one,two,paths,pattern,at_weak,low_p,low,bad,loss = full
    require(rank==first and pattern==weak and (paths,at_weak)==tuple(axis[rank-1][-2:]),
            'independent static first block')
    require(4*n+one+two==9*grids and n==sums[rank][0], 'grid census')
    avoid = [1,13]
    for d in range(2,12):
        avoid.append(sum(normal[:d+1])-4*avoid[-1]-4*avoid[-2])
    require(paths==n+one*avoid[11]+two*avoid[10],'initial block cost')
    require(0<=low<=at_weak and 0<=bad<=PATTERNS and (bad==0)==(low>=N)==(loss==0)
            and 0<=low_p<PATTERNS and bad<=loss<=bad*max(N-low,0),'all-target deficit')
    static = dict(rank=rank,distinct_prefixes=n,grids=grids,one_turn=one,two_turns=two,
                  paths=paths,weak_paths=at_weak,minimum=low,weakest=low_p,
                  deficient_pairs=bad,missing_at_least=loss)
    cross = rows('cross')
    require(len(cross)==len(axis),'cross length')
    full11 = sum(normal[:12])
    merged = {}
    last_cross = 0
    first_cross = None
    for (i,p,_,_,x,y),(j1,p1,extra,cost,weak_cost) in zip(axis,cross):
        require((i,p)==(j1,p1) and 0<=cost<=x and 0<=weak_cost<=y, 'cross totals')
        # Each merged state with r axes changes r*avoid to full11,
        # deleting r-1 origins. Infer the number of such states and
        # check the range implied by the four axes.
        collisions,rem = divmod(extra*avoid[11]-cost,full11-avoid[11])
        require(rem==0 and collisions<=extra<=3*collisions,'axis multiplicities')
        if y-weak_cost<N:
            last_cross = i
        elif first_cross is None:
            first_cross = i
        if i in (256,rank,len(cross),first_cross):
            merged[i] = dict(collisions=collisions,extra_origins=extra,paths=x-cost,
                             weak_paths=y-weak_cost,weak_shortfall=max(0,N-y+weak_cost))
    snapshot = json.loads(read('snapshot.json'))
    require(weak in snapshot['weak_orbit'] and len(set(snapshot['weak_orbit']))==mass,
            'snapshot target')
    credited = snapshot['weak_positions']
    require(credited==sum(n*(48//int(h))*11520 for h,n in snapshot['weak_orders'].items()),
            'snapshot multiplicity')
    gap = (N-axis[last_cross-1][-1]+cross[last_cross-1][-1])*mass
    residual = max(0,gap-credited)
    maximum = 48*11520
    outside = dict(rank=last_cross,minimum_position_gap=gap,existing_positions=credited,
                   remaining_position_gap=residual,minimum_families=(residual+maximum-1)//maximum)
    endings = rows('ending')
    require([row[0] for row in endings]==list(range(1632,1661)),'ending ranks')
    last = branches = 0
    end_results = {}
    end_cut = 0
    for i,saved,eligible in endings:
        require(last<=saved and branches<=eligible<=16*i,'ending events')
        last,branches = saved,eligible
        short = mass*(N-axis[i-1][-1]+cross[i-1][-1])+saved
        if short>0:
            end_cut = i
        if i in range(1643,1648):
            residual = max(0,short-credited)
            end_results[i] = dict(ending_duplicates=saved,deficit=max(0,short),
                                  minimum_families=(residual+maximum-1)//maximum)
    require(end_cut==1646 and end_results[1646]['minimum_families']==157261,'ending cutoff')
    # A later failed plan also excludes every nested subset by inclusion,
    # even if a particular overcount need not be monotone.
    return dict(sha256=digest,positions_per_pattern=N,all_positions=TOTAL,
                patterns=PATTERNS,orbits=4946728,normal_suffixes=W,
                independent_radius_counts=audit,controls=len(prior),examined=len(records),
                first_omitted_cap=limit,above_cap=len(over),positive_excess=sum(over),
                required_score=need,necessary_orbits=necessary,plans=results,
                first_passing_path_count=j,weak_pattern=weak,weak_mass=mass,
                first_block=snapshots,first_weak_pass_after_block=first,
                excluded_by_first_block_through=max(last_fail,rank if bad else 0),static_all=static,
                cross_axis=merged,first_weak_pass_after_cross=first_cross,
                excluded_by_cross_through=last_cross,outside_plan_and_snapshot=outside,
                ending=end_results,excluded_through_rank=max(last_fail,last_cross,end_cut))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native',type=Path,help='also recheck every record of catalog-rank')
    print(json.dumps(report(native=parser.parse_args().native),indent=2))
