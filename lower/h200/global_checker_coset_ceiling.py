"""Strengthen prefix/coset bounds with sound terminal-only coset rewrites."""
from pathlib import Path
from collections import deque,defaultdict
from itertools import product
import sys,json,random,gzip,hashlib
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from model import identity,moves
from family_wave_mixed_incidence_verify import components,mul,inv
from global_checker_route import B
core,trit=components(B)
bycorner={p[:24]:inv(p) for p in core}
assert len(bycorner)==11520
edgeperms=[p[24:36] for p in trit]
assert len(set(edgeperms))==81
def key(p):
    q=mul(p,bycorner[p[:24]])
    t=min(range(81),key=lambda i:bytes(q[j] for j in edgeperms[i]))
    return mul(q,trit[t])
def action(w):
    p=identity
    for c in w:p=mul(p,moves[int(c,16)])
    return p
rng=random.Random(12)
for _ in range(100):
    p=identity
    for j in range(10):p=mul(p,rng.choice(moves))
    h=mul(rng.choice(core),rng.choice(trit))
    assert key(p)==key(mul(p,h))
alpha='0123456789abcdef'; A={0,1,2,5}
best={};terminal=[]
for n in range(6):
    for letters in product(alpha,repeat=n):
        w=''.join(letters); k=key(action(w))
        old=best.get(k)
        if old is None:best[k]=w
        elif w and int(w[-1],16)%8 in A:
            assert (len(old),old)<(len(w),w)
            terminal.append(w)
path=base/'results/global-checker-coset-labelled-rules.txt'
relations=[tuple('' if c=='-' else c for c in s.split()) for s in path.read_text().splitlines()]
rank=lambda w:(len(w),w)
from model import play
for a,b in relations:
    assert a and rank(b)<rank(a)
    assert play(identity,[int(c,16) for c in a])==play(identity,[int(c,16) for c in b])
internal=[a for a,b in relations]
terminal_set=set(terminal)
# The terminal rules apply only at the end of a coset representative.
terminal_bytes=('\n'.join(sorted(terminal_set))+'\n').encode()
terminal_path=base/'results/global-checker-coset-terminal5.txt.gz'
terminal_path.write_bytes(gzip.compress(terminal_bytes,mtime=0))
go=[{}];fail=[0];bad=[False];end=[False]
for words,kind in ((internal,0),(terminal,1)):
    for w in words:
        p=0
        for c in w:
            if c not in go[p]:
                go[p][c]=len(go);go.append({});fail.append(0);bad.append(False);end.append(False)
            p=go[p][c]
        (bad if kind==0 else end)[p]=True
q=deque()
for c in alpha:
    if c in go[0]:q.append(go[0][c])
    else:go[0][c]=0
while q:
    p=q.popleft();bad[p]|=bad[fail[p]];end[p]|=end[fail[p]]
    for c in alpha:
        if c in go[p]:
            t=go[p][c];fail[t]=go[fail[p]][c];q.append(t)
        else:go[p][c]=go[fail[p]][c]
dp={0:1};counts=[0]
for d in range(1,16):
    nxt=defaultdict(int);total=0
    for s,n in dp.items():
        for i,c in enumerate(alpha):
            t=go[s][c]
            if bad[t]:continue
            nxt[t]+=n
            if i%8 in A and not end[t]:total+=n
    dp=nxt;counts.append(total)
    if d<=4:
        brute=0
        for w in product(alpha,repeat=d):
            s=''.join(w)
            if int(s[-1],16)%8 not in A or any(x in s for x in internal if len(x)<=d):continue
            if any(s[-j:] in terminal_set for j in range(1,min(len(s),5)+1)):continue
            brute+=1
        assert brute==total,(d,brute,total)
N=31408133379194880000000
rows=[]
for d in (13,14,15):
    cosets=1+sum(counts[:d+1]);bound=2*cosets*933120
    rows.append(dict(depth=d,coset_upper=str(cosets),either_side_upper=str(bound),fraction=bound/N))
out=dict(terminal_rules=len(terminal),terminal_sha256=hashlib.sha256(terminal_bytes).hexdigest(),automaton_states=len(go),ending_A_by_length=list(map(str,counts)),
         positions=str(N),bounds=rows,
         scope='Either single checkerboard continuation after a prefix of at most d arbitrary turns, with unlimited continuation. Overlap ignored.')
print(json.dumps(out,indent=2))
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
