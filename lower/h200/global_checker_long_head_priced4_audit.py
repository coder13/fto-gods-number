"""Shallow full-labelled control for the priced-tail projection."""
from collections import Counter
from pathlib import Path
import json
import subprocess
import tempfile

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, mul, proj
from global_checker_interleaved_projection import quotient, norm
from global_checker_route import A, B, End
from global_checker_segment_supply import prepare
from model import frames, identity, moves


def bank(faces):
    letters = [moves[f+s] for f in faces for s in (0,8)]
    seen = {identity:0}
    layer = [identity]
    for d in range(1,5):
        nxt = []
        for p in layer:
            for m in letters:
                q = mul(p,m)
                if q not in seen:
                    seen[q] = d
                    nxt.append(q)
        layer = nxt
    return Counter((proj(p,S[0]), d) for p,d in seen.items() if d)


def main():
    _, index, _, _, _ = quotient(0)
    targets = sorted({index[norm(bytes(f[i] for i in S[0]))] for f in frames} |
                     {index[norm(act(bytes(frames[0][i] for i in S[0]),proj(m,S[0])))]
                      for m in moves})
    data,_ = prepare(0,[End(A),End(B)])
    data += str(len(targets))+'\n'+' '.join(map(str,targets))+'\n1 5 5 2\n'
    with tempfile.TemporaryDirectory(prefix='fto-priced4-audit-') as td:
        exe = str(Path(td)/'count')
        subprocess.run(['c++','-O2','-std=c++17',str(ROOT/'global_checker_long_head_priced4.cpp'),
                        '-o',exe],check=True,timeout=30)
        raw = subprocess.run([exe],input=data,text=True,capture_output=True,
                             check=True,timeout=45).stdout
    counts = {(int(s),int(k),targets[int(j)],int(e)):int(n)
              for s,k,j,b,e,n in (line.split() for line in raw.splitlines())}
    banks = [bank(A),bank(B)]
    direct = Counter()
    for first in (0,1):
        for k in (2,3):
            def visit(p, depth, cost, weight):
                if depth == k:
                    return
                side = (first+depth)%2
                for (move,d),mult in banks[side].items():
                    if cost+d+(k-depth-1)>5:
                        continue
                    if depth==k-1 and d not in (3,4):
                        continue
                    q = act(p,move)
                    if depth==k-1:
                        if cost>=1:
                            direct[first,k,index[norm(q)],d] += weight*mult
                    else:
                        visit(q,depth+1,cost+d,weight*mult)
            starts = Counter(norm(bytes(f[i] for i in S[0])) for f in frames)
            for p,mult in starts.items():
                visit(p,0,0,mult)
    for (s,k,j,e),n in counts.items():
        assert direct[s,k,j,e] == 12*n, (s,k,j,e,n,direct[s,k,j,e])
    result = dict(comparisons=len(counts),frames=len(frames),max_price=5,
                  full_labelled_bank_depth=4, scope='Shallow projected tuple counts only.')
    (ROOT/'results/global-checker-long-head-priced4-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__ == '__main__':
    main()
