"""Check positive B decisions in both models and lift to the 96 fixed B neighbors. No negative conclusions."""
from pathlib import Path
import os,sys,json
from collections import Counter
here=Path(__file__).resolve().parent
H=Path(os.getenv('FTO_H200',str(Path(__file__).resolve().parents[3]/'lower/h200')))
sys.path[:0]=[str(here.parent/'portfolio'),str(H)]
from check import G,act,select,which,moves,pairs
from extend23 import check
from single_target import check_solution
def decode(s):return [int(c,16) for c in s]
def encode(w):return ''.join(format(i,'x') for i in w)
def image(x,p,c):return act(c,act(x,p))
def word(w,p):
    inv=bytes(p.index(j) for j in range(60))
    return [moves.index(act(inv,act(moves[i],p))) for i in w]
source=json.loads((here/'B-selected-controls.json').read_text())
B=bytes.fromhex(source[0]['from_B'])
choices={act(B,p):list(w) for p,w in pairs.items() if set(which(act(B,p)))&set(select)}
assert len(choices)==96
positive=json.loads((here/'B-positive.json').read_text())
results={};stats=Counter()
for name,w in positive.items():
    v=check_solution(here/(name+'.tsv'),decode(w),21)
    x=bytes.fromhex(v['state'])
    for p,c in G:
        y=image(x,p,c)
        if y not in choices:continue
        a=choices[y];b=word(decode(w),p)
        check(y,b,21);check(B,a+b,23)
        assert y not in results or results[y][0]==name
        results[y]=(name,encode(a),encode(b))
    print(name, w, 'verified frame',v['frame'])
for y,(n,a,w) in results.items():stats[n]+=1
assert set(stats)==set(positive) and all(n==16 for n in stats.values())
(here/'B-selected-positive.tsv').write_text(''.join(f'{n}\t{a}\t{y.hex()}\t{w}\n' for y,(n,a,w) in sorted(results.items(),key=lambda r:r[1])))
print('Class counts',dict(stats),'verified',len(results),'out of',len(choices))
