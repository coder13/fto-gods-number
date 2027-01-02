"""Upper-bound single-checkerboard finishes with a total move budget."""
import argparse,collections,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import identity,moves,allow,play,require
from global_checker_route import A,B,End
from global_checker_cells import HIST
from checker_coset_automaton import rank

def patterns():
    rules=set()
    def add(x,y):
        require(play(identity,x)==play(identity,y),'labelled identity')
        if rank(y)<rank(x):rules.add(tuple(x))
    for line in (HERE.parent/'results/global-checker-coset-labelled-rules.txt').read_text().splitlines():
        x,y=(tuple(int(c,16) for c in s) if s!='-' else () for s in line.split())
        add(x,y)
    for x,y in json.loads((HERE.parent/'results/global-checker-shortlex-rules.json').read_text()).items():
        add(tuple(int(c,16) for c in x),tuple(int(c,16) for c in y))
    for a in range(16):
        for b in range(16):
            if not allow[16*a+b]:rules.add((a,b))
    return rules

def prefix_counts(depth):
    # Aho-Corasick for forbidden labelled substrings.
    go=[{}];fail=[0];bad=[False]
    for w in patterns():
        s=0
        for m in w:
            if m not in go[s]:
                go[s][m]=len(go);go.append({});fail.append(0);bad.append(False)
            s=go[s][m]
        bad[s]=True
    q=collections.deque(go[0].values())
    for m in range(16):go[0].setdefault(m,0)
    while q:
        s=q.popleft();bad[s]|=bad[fail[s]]
        for m in range(16):
            if m in go[s]:
                t=go[s][m];fail[t]=go[fail[s]][m];q.append(t)
            else:go[s][m]=go[fail[s]][m]
    layer=collections.Counter({go[0][m]:1 for m in range(16) if m%8 in A})
    out=[1,sum(layer.values())]
    for _ in range(2,depth+1):
        nxt=collections.Counter()
        for s,n in layer.items():
            for m in range(16):
                t=go[s][m]
                if not bad[t]:nxt[t]+=n
        layer=nxt;out.append(sum(layer.values()))
    return out,len(go)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);a=p.parse_args()
    assert not a.output.exists();t=time.perf_counter()
    # Independently rebuild the full checkerboard BFS and check its histogram.
    h=End(B)
    require(sum(HIST)==933120 and max(h.depth)==len(HIST)-1,'H diameter')
    counts,states=prefix_counts(15)
    ball=[sum(HIST[:min(n+1,len(HIST))]) for n in range(24)]
    N=31408133379194880000000
    rows=[]
    for d in (13,14,15):
        # Start with an H word then an arbitrary prefix in the reverse
        # solution direction. Move all initial B turns of the latter into H.
        # The remaining normal prefix starts in A, or is empty.
        terms=[ball[23]]+[counts[i]*ball[23-i] for i in range(1,d+1)]
        upper=2*sum(terms)
        rows.append(dict(setup_depth=d,position_upper=str(upper),fraction=upper/N,
                         terms_per_side=list(map(str,terms))))
    out=dict(prefix_counts_starting_A=list(map(str,counts)),automaton_states=states,
             checkerboard_ball=ball,bounds=rows,seconds=time.perf_counter()-t,
             scope='Upper bound for B* then unrestricted setup, total <=23, setup <=d. '
                   'Includes both conjugate sides; no overlap subtraction. Native H BFS and '
                   'labelled rewrite identities checked. No coverage credited.')
    a.output.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
