"""Remove guaranteed duplicate endpoints at the setup/one-interruption seam."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from global_checker_route import A,B
from model import identity,moves,solved,require

ROOT=Path(__file__).resolve().parent/'results/family-wave'

def mul(a,b):return bytes(a[i] for i in b)

def small(side,total=4,setup=2):
    """Explicit coloured-state control; no extrapolation from these layers."""
    other=set(range(8))-set(side)
    h={identity:0};q=[identity]
    for p in q:
        if h[p]==total:continue
        for f in side:
            for m in (f,f+8):
                z=mul(p,moves[m])
                if z not in h:h[z]=h[p]+1;q.append(z)
    hs=[{mul(solved,p) for p in q if h[p]<=d} for d in range(total+1)]
    ls=[set(x) for x in hs]
    for d in range(1,total+1):
        for p in q:
            if h[p]>=d:continue
            for f in other:
                for a in (f,f+8):
                    for r in q:
                        if h[p]+1+h[r]<=d:
                            ls[d].add(mul(mul(mul(solved,p),moves[a]),r))
    full=set();trim=set()
    def visit(word,p):
        d=len(word)
        for z in ls[total-d]:
            x=mul(z,p);full.add(x)
            # p is the setup in forward order, after the suffix.
            if d:
                a=word[0];f=a%8;l=total-d
                if f in side or z in hs[l]:continue
                if l and any(z in {mul(y,moves[v]) for y in hs[l-1]}
                             for v in (f,f+8)):continue
            trim.add(x)
        if d==setup:return
        for a in range(16):visit(word+(a,),mul(p,moves[a]))
    visit((),identity)
    require(full==trim,'small exhaustive absorption union')
    return len(full)

def run(recheck_native=False):
    tp=ROOT/'checker-interrupt-trim.json'
    vp=ROOT/'checker-interrupt-capacity-v9/bounds.json'
    t=json.loads(tp.read_text());v=json.loads(vp.read_text())
    np=ROOT.parent/'global-checker-absorb-v1/native.json'
    native=json.loads(np.read_text())
    require(native['histogram'][:len(v['subgroup_histogram'])]==v['subgroup_histogram']
            and not any(native['histogram'][len(v['subgroup_histogram']):])
            and len(native['checks'])==16 and all(n==0 for _,_,n in native['checks']),
            'native orbit and disjointness certificate')
    if recheck_native:
        import global_checker_absorb
        require(global_checker_absorb.run()==native,'native recheck')
    h=v['subgroup_histogram'];caps=list(map(int,v['suffix_caps']))
    require(sum(h)==933120 and len(caps)==24,'input census')
    H=lambda d:sum(h[:max(0,d+1)])
    base=removed=0
    for row in t['rows']:
        for d,n in enumerate(row['eligible_prefixes']):
            n=int(n);base+=n*caps[23-d]
            if d:
                # The setup starts with an opposite move a. Endpoints in
                # H_l or H_(l-1) a^± can move that turn into the suffix.
                removed+=n*(H(23-d)+2*H(22-d))
    require(base==int(t['upper']) and 0<removed<base,'bound arithmetic')
    return dict(native_input_sha256=sha256(np.read_bytes()).hexdigest(),
        trim_input_sha256=sha256(tp.read_bytes()).hexdigest(),
        capacity_input_sha256=sha256(vp.read_bytes()).hexdigest(),
        small_controls=[small(A),small(B)],previous=str(base),
        removed=str(removed),upper=str(base-removed),
        fraction=(base-removed)/int(t['population']),
        scope='Conditional restricted-language upper bound; uses native disjointness census and frozen suffix capacities. No new coverage.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path);p.add_argument('--recheck-native',action='store_true');a=p.parse_args();out=json.dumps(run(a.recheck_native),indent=2)+'\n'
    if a.output:
        with a.output.open('x') as f:f.write(out)
    print(out,end='')
