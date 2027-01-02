"""Bind test batches to consecutive sorted fixed corners, with archived anchors."""
from six_axis_count import bind, CASES
from six_half import write
from six_group_scan import G,half,perm,inv
from model import require,step
from fixed_rows import fixed
from order_six import ROOT,audit
from six_supergroup import D,validate

OPTIONS={
    1089:([1089,1090],None),
    1081:([1081,1085,1083,1084],1082),
    1075:([1075,1076,1078,1077],1076),
    1080:([1080,1082],1082),
    10490:([10490,10491],10491),
}

def batch(base):
    ids,anchor=OPTIONS[base]
    if anchor is None:
        bind(False)
        return CASES
    path=ROOT/'six-samples'
    rows=[row for p in path.glob('*/words.tsv') for row in p.read_text().splitlines()
          if row.startswith(str(anchor)+'\t')]
    require(rows,'anchor missing')
    x=bytes.fromhex(rows[0].split()[1])
    b=x[24:]
    stab=[g for g in G if step(g[1],step(x,g[0][24:]))==b]
    require(len(stab)==6,'not an order-six body')
    corners=sorted(frozenset.intersection(*(fixed(g) for g in stab)))
    require(len(corners)==6,'corner count')
    offset=anchor-corners.index(x[:24])
    require(all(offset<=j<offset+6 for j in ids),'case moved')
    q=[None]*offset+[r+b for r in corners]
    audit(q,rows[:1])
    for i,j in zip(ids[::2],ids[1::2]):
        require(step(q[i],D)==q[j],'bad flip')
        for target in (q[i],q[j]):validate(target)
        L,k,h,_,_=half(perm(q[i]))
        L2,k2,h2,_,_=half(perm(q[j]))
        require(h==h2 and len(h)==48 and k==k2 and {inv(a) for a in L2}==L2,'different quotient')
    return {i:q[i] for i in ids}

def write_specs(tmp,cs,targets):
    t=list(targets.values())
    path=tmp/'model'
    first=write(tmp,cs,t[0])
    if len(t)<4:return
    original=path.read_bytes()
    second=write(tmp,cs,t[2])
    data=path.read_bytes()[len(original):]
    path.write_bytes(original)
    # Match the actual lift permutations on edges and centers. Their
    # corner order may differ. Keep each target and H representative paired.
    order=[next(i for i,v in enumerate(second) if v[24:]==u[24:]) for u in first]
    require(sorted(order)==list(range(8)) and order[4:]==[i+4 for i in order[:4]],'incompatible graphs')
    size=2*len(cs)
    def arrange(start,width):
        return b''.join(data[start+k*width:start+(k+1)*width] for k in order)
    (tmp/'other').write_bytes(arrange(0,60)+arrange(480,size)+data[480+8*size:])
