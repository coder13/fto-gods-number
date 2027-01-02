"""Native profiles for sliding any <=2-turn suffix across an interior run."""
import json,struct,subprocess,tempfile
from collections import Counter
from pathlib import Path
from time import monotonic
from global_checker_route import A,B,End,factor
from model import identity
ROOT=Path(__file__).resolve().parent

def encode(e,faces):
    support=set(range(24,36))|{36+3*f+i for f in faces for i in range(3)}
    _,ca=factor(e.moves,set(identity)-support)
    _,ta=factor(e.moves,support)
    data=b''.join(e.core+e.trit)
    data+=b''.join(struct.pack('<8H',*r) for r in ca)
    data+=bytes(x for r in ta for x in r)+bytes(e.depth)
    short=[x for x,d in enumerate(e.depth) if 0<d<=2]
    assert len(short)==56
    lines=[str(len(short))]
    for x in short:
        path=e.path(x)
        # each signed generator's inverse is the adjacent index
        inv=[e.moves.index((m+8)%16) for m in reversed(path)]
        lines.append(f"{x} {len(path)} {inv[0]} {inv[1] if len(inv)>1 else -1}")
    return data, ('\n'.join(lines)+'\n').encode()

def profiles():
    a,b=End(A),End(B)
    da,sa=encode(a,A);db,sb=encode(b,B)
    with tempfile.TemporaryDirectory(prefix='fto-slide2-') as td:
        exe=str(Path(td)/'slide')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_run_slide2.cpp'),'-o',exe],check=True,timeout=30)
        p=subprocess.run([exe],input=da+db+sa+sb,capture_output=True,check=True,timeout=45)
    raw=p.stdout
    assert len(raw)==2*933119*17
    out=[]
    for side in range(2):
        chunk=raw[side*933119*17:(side+1)*933119*17]
        c=Counter(struct.iter_unpack('<BQQ',chunk))
        assert sum(c.values())==933119
        out.append(c)
    return out

def calculate(ps,kmax,budget):
    # A right mask only matters through its intersections with possible
    # commuting masks of the opposite board.
    compact=[]
    for side,p in enumerate(ps):
        cm=sorted({c for d,r,c in ps[1-side]})
        ci={c:i for i,c in enumerate(cm)}
        opposite=sorted({c for d,r,c in ps[side]})
        sig={r:sum(1<<i for i,c in enumerate(opposite) if r&c) for d,r,c in p}
        # ci for a run's commuting mask uses the previous board's ordering.
        compact.append((p,sig,ci))
    profiles=[]
    for p,sig,ci in compact:
        h=Counter()
        for (d,r,c),n in p.items():h[d,sig[r],ci[c]]+=n
        profiles.append(h)
    out={}
    for first in range(2):
        dp=Counter()
        for (d,r,c),n in profiles[first].items():
            if d<=budget:dp[d,r]+=n
        out[first,1]=sum(dp.values())
        for k in range(2,kmax+1):
            side=(first+k-1)%2
            hist=Counter()
            for (d,r,c),n in profiles[side].items():hist[d]+=n
            out[first,k]=sum(n*m for (d,r),n in dp.items()
                              for e,m in hist.items() if d+e<=budget)
            nxt=Counter()
            for (d,r),n in dp.items():
                for (e,s,c),m in profiles[side].items():
                    if d+e<=budget and not r&(1<<c):
                        nxt[d+e,s]+=n*m
            dp=nxt
    return out

def main():
    start=monotonic()
    ps=profiles()
    rows=[]
    pop=376897600550338560000000
    for budget in (21,23):
        t=calculate(ps,9,budget);cum=12
        for k in range(1,10):
            exact=12*(t[0,k]+t[1,k]);cum+=exact
            rows.append(dict(budget=budget,runs=k,upper=cum,percent=100*cum/pop))
    result=dict(population_fixed_frame=pop,rows=rows,
        profiles=[dict(raw=len(p),comm_masks=len({c for d,r,c in p})) for p in ps],
        seconds=round(monotonic()-start,3),
        scope='Upper bounds on fixed-frame endpoints via shortest/fewest-runs/lex '
              'normalization and sliding any right suffix of length at most two '
              'across a commuting interior run. Counts tuples, not distinct states. '
              'Native group prices and census are computational premises.')
    old=json.loads((ROOT/'results/global-checker-run-frontier.json').read_text())
    oldrows={(r['budget'],r['runs']):r['upper'] for r in old['rows']}
    assert all(r['upper']<=oldrows[r['budget'],r['runs']] for r in rows
               if (r['budget'],r['runs']) in oldrows)
    (ROOT/'results/global-checker-run-slide2.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([(r['budget'],r['runs'],round(r['percent'],6)) for r in rows]))
if __name__=='__main__':main()
