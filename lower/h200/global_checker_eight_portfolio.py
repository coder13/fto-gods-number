"""Exact retrospective subset frontier for 16 directed forward choices."""
from global_checker_eight_union import get,folder,require,json
from collections import Counter
names='03647812fb5ea9dc'
prices=dict(zip(names[:8],[14874062,8245216,9371785,13082380,10426725,14370458,14046609,22920832]))
prices.update({r['first']:r['probes'] for r in json.loads((folder/'eight-prices/prices.json').read_text())})
def run():
    base=get(folder/'four/splice-left.txt.gz')
    sets=[get(folder/('eight'+m)/('added.tsv.gz' if m=='0' else 'standalone.tsv.gz')) for m in names]
    masks={x:0 for x in base}
    for i,s in enumerate(sets):
        for x in s:masks[x]|=1<<i
    size=1<<len(names)
    histogram=Counter(masks.values())
    below=[histogram[i] for i in range(size)]
    cost=[0]*size
    for i,m in enumerate(names):
        b=1<<i
        for j in range(size):
            if j&b:
                below[j]+=below[j^b]
                cost[j]+=prices[m]
    # A target remains open exactly when every incident slice is unselected.
    missing=below[::-1]
    def label(k):return ''.join(m for i,m in enumerate(names) if k>>i&1)
    def audit(k):
        left=base.difference(*(sets[i] for i in range(len(names)) if k>>i&1))
        require(len(left)==missing[k],'subset')
        return [label(k),cost[k],len(left)]
    best=[]
    for k in sorted(range(size),key=lambda x:(cost[x],missing[x],x)):
        if not best or missing[k]<best[-1][2]:best.append(audit(k))
    require(base.difference(*sets)==get(folder/'eightc/left.txt.gz'),'full union')
    report=dict(probes=prices,exclusive={m:histogram[1<<i] for i,m in enumerate(names)},
        multiplicity=dict(sorted(Counter(x.bit_count() for x in masks.values()).items())),
        minimum_gaps_at_each_size=[audit(min((j for j in range(size) if j.bit_count()==i),key=lambda k:(missing[k],cost[k]))) for i in range(17)],
        frontier=best)
    (folder/'eight-merge16/portfolio.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['exclusive'],report['multiplicity'],len(best),best[-1])
    for pct in (25,50,75,90):
        print(pct,[r for r in best if 100*r[1]<=pct*cost[-1]][-1])
if __name__=='__main__':run()
