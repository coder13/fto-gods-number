"""Independent shallow frontier and constructive-ledger checks."""
import json,struct,subprocess,tempfile
from collections import Counter
from pathlib import Path
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_route import A,B
from global_checker_entry_supply import pack,POP
from model import moves,solved,allow,step

def main():
    sites=S[0];idx={v:i for i,v in enumerate(sites)}
    colors=sorted({solved[i] for i in sites})
    start=bytes(colors.index(solved[i]) for i in sites)
    ps=[bytes(idx[m[i]] for i in sites) for m in moves]
    commute={(i,j):i%8!=j%8 and step(moves[i],moves[j])==step(moves[j],moves[i])
             for i in range(16) for j in range(16)}
    # Directly test every letter for mobility through all its successors.
    brute=Counter()
    def visit(z,w):
        frontier=[m for i,m in enumerate(w) if all(commute[m,n] for n in w[i+1:])]
        for side,first in enumerate((A,B)):
            if not any(m%8 in first for m in frontier):brute[pack(z),side,len(w)]+=1
        if len(w)==3:return
        for m,p in enumerate(ps):
            if not w or allow[16*w[-1]+m]:
                visit(bytes(z[i] for i in p),w+(m,))
    visit(start,())
    payload=' '.join(map(str,[v for p in ps for v in p]+list(allow)+list(start)))
    with tempfile.TemporaryDirectory(prefix='fto-frontier-audit-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_paid_pair_frontier.cpp'),'-o',exe],check=True,timeout=30)
        raw=subprocess.run([exe,'--shallow'],input=payload.encode(),capture_output=True,check=True,timeout=30).stdout
    assert len(raw)==369600*(4+30*8)
    for k,*v in struct.iter_unpack('<I30Q',raw):
        for side in range(2):
            for d in range(4):assert v[15*side+d]==brute[k,side,d]
            assert not any(v[15*side+4:15*(side+1)])
    bound=json.loads((ROOT/'results/global-checker-paid-pair-frontier-bound.json').read_text())
    loose=json.loads((ROOT/'results/global-checker-paid-pair-bound.json').read_text())
    exact=json.loads((ROOT/'results/global-checker-paid-pair-d1-all.json').read_text())
    for r,l,e in zip(bound['rows'],loose['rows'],exact['rows']):
        for budget in ('21','23'):
            for order in ('AB','BA'):
                assert all(x<=y for x,y in zip(r['orders'][order][budget],l['orders'][order][budget]))
            assert e[f'states{budget}']<=r['orders']['AB'][budget][1]
    result=dict(shallow_words=sum(brute.values()),max_depth=3,
        palettes_checked=369600,constructive_slices_checked=24,
        frontier_le_unfiltered=True,constructive_union_le_frontier_bound=True,
        scope='Independent shallow frontier check and inequalities against the depth-one AB ledger.')
    (ROOT/'results/global-checker-paid-pair-frontier-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
