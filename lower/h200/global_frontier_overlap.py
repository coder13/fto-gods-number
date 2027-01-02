"""Upper-bound the intersection of two independent positive constructions.

All profile masses are oriented counts divided by twelve. For a fixed
template order its named bodies by descending number of solved corners.
Each coordinate of a common subset fits inside both ordered profiles.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from global_frontier_lift import anchor, R
from model import require

DEPTH_COUNTS = {13:3037977,14:29443181,15:315178191}
RETURN_SOURCE = '88b922118a54363d8ee44fd4d796b8c71a63cccfe7264ddad7292ff54b24d1b3'


def size(counts):
    return sum(n*mass for n,mass in counts.items())


def frontier():
    data = gzip.decompress((R/'global-frontier-returns.tsv.gz').read_bytes())
    bank = anchor(data+(R/'global-return-seeds.tsv').read_bytes())
    census = json.loads((R/'global-frontier-lift.json').read_text())
    require(census['seed_digest']==sha256(data).hexdigest(),'frontier digest')
    hist = defaultdict(Counter)
    for r in census['rows']:
        d = r['depth']
        amounts = Counter(x[24:] for x,w in bank[int(d!=0)].items()
                          if len(w)+max(0,d-1)<=23)
        require(sum(amounts.values())==r['completions'] and
                len(amounts)==r['named'],'projection capacity')
        for j,n in enumerate(sorted(amounts.values(),reverse=True),1):
            hist[j][n] += r['projections']
    require(sum(map(size,hist.values()))==census['constructed_positions'],'frontier mass')
    return hist


def centres():
    weights = Counter()
    for line in (R/'global-frontier-centres.tsv').read_text().splitlines():
        d,n = map(int,line.split())
        require(0<=d<=10 and n>0,'centre shell')
        weights[min(15,23-d)] += n
    require(sum(weights.values())==15400**2,'centre census')
    per_depth = Counter()
    hist = defaultdict(Counter)
    for line in (R/'global-frontier-profile.tsv').read_text().splitlines():
        d,j,n,mass = map(int,line.split())
        require(d in weights and 1<=j<=576 and 1<=n<=11520 and mass>0,'profile')
        per_depth[d] += n*mass
        hist[j][n] += weights[d]*mass
    require(per_depth==DEPTH_COUNTS and sum(map(size,hist.values()))==71143469403816674,
            'return mass')
    return hist


def cap(a,b):
    # A histogram records exact counts. Threshold k survives in a pair
    # only if both histograms have an entry of height at least k.
    x = y = total = 0
    for k in range(max(max(a,default=0),max(b,default=0)),0,-1):
        x += a[k]
        y += b[k]
        total += min(x,y)
    return total


def flatten(hist):
    all_rows = Counter()
    for row in hist.values():
        all_rows.update(row)
    return all_rows


def report():
    a,b = frontier(),centres()
    x,y = size(flatten(a)),size(flatten(b))
    flat = cap(flatten(a),flatten(b))
    overlap = sum(cap(a[j],b[j]) for j in set(a)&set(b))
    require(0<=overlap<=flat<=min(x,y),'overlap accounting')
    return dict(centre_source_sha256=RETURN_SOURCE,frontier_positions=x,centre_floor=y,
                per_body_cap=flat,oriented_intersection_divided_by_twelve_cap=overlap,
                gain_over_centre_floor=x-overlap,union_at_least=x+y-overlap,
                unclassified_at_most=31408133379194880000000-(x+y-overlap))


if __name__ == '__main__':
    print(json.dumps(report(),indent=2))
