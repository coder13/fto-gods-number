"""Audit every axis positive. Only new IDs are returned to the combined ledger."""
from model import corner_tree,require
from order_six import ROOT,targets,audit

BANK=ROOT/'six-axis'
# Each entry is (base, new IDs, already recorded controls or companions).
# Distinct spellings can occur. Never infer missing targets from these files.
RUNS={
    'joint-control':(1081,set(),{1081,1083,1084,1085}),
    'joint-compare':(1081,set(),{1081,1083,1084,1085}),
    '1075a':(1075,set(),{1075,1077}),
    '1075b':(1075,{1075},{1076,1077}),
    '1075c':(1075,{1078},{1077}),
    '1080a':(1080,{1080},{1082}),
    '10490a':(10490,set(),{10491}),
    '10490b':(10490,{10490},set()),
}

def samples(q):
    from six_axis_targets import OPTIONS
    result={}
    for name,(base,new,known) in RUNS.items():
        rows=audit(q,(BANK/name/'words.tsv').read_text().splitlines())
        require(not new&known and set(rows)==new|known,'changed axis positives')
        require(set(rows)<=set(OPTIONS[base][0]),'unrequested target')
        for i in new:
            require(i not in result,'duplicate new ID')
            result[i]=rows[i]
    return result

def verify(q=None):
    from six_axis_engine import recover_all
    from six_axis_targets import batch
    if q is None:q=targets()
    cs=sorted(corner_tree())
    accepted=samples(q)
    for name,(base,new,known) in RUNS.items():
        trial=BANK/name
        ids=batch(base)
        require(all(q[i]==x for i,x in ids.items()),'wrong queue binding')
        rebuilt=recover_all(ids,(trial/'matches').read_text(),cs)
        require(rebuilt==(trial/'words.tsv').read_text(),'axis trace mismatch')
        checked=audit(q,rebuilt.splitlines())
        require(all(checked[i]==accepted[i] for i in new),'witness mismatch')
        print(name,'new',sorted(new),'overlap',sorted(known))
    print('new verified axis samples',len(accepted))
    return accepted

if __name__=='__main__':verify()
