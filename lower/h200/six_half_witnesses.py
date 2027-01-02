"""Verify the K0 sampler's two-model witnesses and original midpoint routes."""
from order_six import audit,targets,ROOT
from model import require
BANK=ROOT/'six-half'
# Each row identifies the original base and exactly the accepted targets.
RUNS={'10493a':(10493,{10493,10494}),'1074a':(1074,set()),'1074b':(1074,set()),
      '10493b':(10493,{10493,10494}),'1074c':(1074,{1074}),'1074d':(1074,{1074,1079}),
      '1081a':(1081,{1081,1085}),'1083a':(1083,{1083,1084}),'1089a':(1089,{1089,1090}),
      '10512a':(10512,{10512}),'10514a':(10514,{10514})}

def samples(q):
    rows={}
    for name,(_,expected) in RUNS.items():
        supplied=(BANK/name/'words.tsv').read_text().splitlines()
        require({int(r.split()[0]) for r in supplied}==expected,'changed sample IDs')
        for i,w in audit(q,supplied).items():
            if i not in rows or len(w)<len(rows[i]):rows[i]=w
    return rows

def verify(q=None):
    from six_half import CASES,PAIRS
    from six_half_sample import recover,register
    from model import corner_tree
    if q is None:q=targets()
    cs=sorted(corner_tree())
    hits=samples(q)
    for name,(base,expected) in RUNS.items():
        trial=BANK/name
        register(base,q)
        pair={base,PAIRS[base]}
        require(expected<=pair and all(q[i]==CASES[i] for i in pair),'wrong target pair')
        words=recover(base,trial/'matches',cs)
        require(words==(trial/'words.tsv').read_text(),'raw witness mismatch')
        print(name,'replayed',sorted(expected))
    print('verified K0 samples',len(hits))

if __name__=='__main__':verify()
