"""Match the guard-neighbor witness prefix with its orbit under the stabilizer."""
from check import *
stab=[(p,c) for p,c in G if act(c,act(Astate,p))==Astate]
def endpoint(i,j):return act(act(Astate,moves[i]),moves[j])
def orbit(y):return {act(c,act(y,p)) for p,c in stab}
def enters(y):return any(k in select for k in which(y))
found=orbit(endpoint(1,8));other=orbit(endpoint(0,3))
choices={endpoint(i,j) for i,j in pairs.values() if enters(endpoint(i,j))}
assert len(stab)==len(found)==len(other)==48 and len(choices)==96
assert choices==found|other and endpoint(0,9) in found
assert not any(enters(y) for y in [Astate]+[act(Astate,m) for m in moves])
print('A',Astate.hex())
print('09 represented by 18',endpoint(0,9).hex())
print('03 other orbit',endpoint(0,3).hex())
for label,x in [('mixed',json.loads(Path('portfolios.json').read_text())['chosen']['orbit_ids']),('robust',json.loads(Path('robust-certified.json').read_text())['best']['chosen'])]:
    good=lambda y:bool(set(which(y)) & set(x))
    print(label,'distance > 2 from A',not any(good(y) for y in [Astate]+[act(Astate,m) for m in moves]+[endpoint(i,j) for i,j in pairs.values()]))

# Project's solved 18 neighbor, from guard-fullstate-60s.json.
sol=[10, 13, 6, 10, 1, 7, 12, 6, 11, 0, 7, 2, 0, 1, 4, 0, 12, 8, 2, 1, 13]
assert len(sol)==21
for p,c in stab:
    if act(c,act(endpoint(1,8),p))==endpoint(0,9):
        inv=bytes(p.index(j) for j in range(60))
        w=[moves.index(act(inv,act(moves[i],p))) for i in sol]
        y=endpoint(0,9)
        for m in w:y=act(y,moves[m])
        assert y in goals
        print('Verified native witness from 09',''.join(format(i,'x') for i in w))
        break
