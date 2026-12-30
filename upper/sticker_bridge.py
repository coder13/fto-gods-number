"""Generate the finite tables in Fto/StickerBridge.lean from sticker geometry.
Run python3 upper/sticker_bridge.py to compare with the committed tables.
"""
from pathlib import Path
from math import prod
from convert import faces, native, move, initial, rows, frames, facepairs

# Geometry and sticker order from check-symmetric.cjs, independent of native moves.
names = 'U R F L B BL D BR'.split()
normals = [(1,1,1),(1,-1,1),(-1,-1,1),(-1,1,1),(1,1,-1),(-1,1,-1),(-1,-1,-1),(1,-1,-1)]
bary = [(7,1,1),(5,2,2),(4,4,1),(2,5,2),(1,7,1),(4,1,4),(2,2,5),(1,4,4),(1,1,7)]
def by(p,n):
    return tuple(a*b for a,b in zip(p,n))

places = [by((b,a,c) if (i%2==0)==(i<4) else (a,b,c),n)
          for i,n in enumerate(normals) for a,b,c in bary]
assert len(set(places)) == 72

def turn(p,n):
    x,y,z = by(p,n)
    return p if x+y+z <= 3 else by((y,z,x) if prod(n)==1 else (z,x,y),n)

perms = [[places.index(turn(p,n)) for p in places] for n in normals]
moves = [[q.index(j) for j in range(72)] for q in perms] + perms
translation = [move(n) for n in names] + [move(n+"'") for n in names]
colours = [native[faces.index(n)] for n in names]
first = [None]*60
second = [None]*60
for j in range(72):
    col = colours[j//9]
    if j%9 in (2,5,7):
        continue
    label = col + (36 if j%9 in (1,3,6) else 0)
    options = [i for i in range(60) if initial[i]==label and
               all(initial[rows[m][i]]%36==colours[q[j]//9] for m,q in zip(translation,moves))]
    assert len(options)==1,(j,options)
    first[options[0]]=second[options[0]]=j

def faceid(f):
    return names.index(faces[f])
for i,pair in enumerate(facepairs,24):
    a,b = sorted(map(faceid,pair), key=lambda f:prod(normals[f]), reverse=True)
    k, = [t for t in range(3) if normals[a][t]!=normals[b][t]]
    first[i],second[i] = [9*f+next(j for j in (2,5,7) if abs(places[9*f+j][k])==1) for f in (a,b)]
assert sorted(set(first+second))==list(range(72))
for m,q in zip(translation,moves):
    for table in (first,second):
        assert all(q[table[i]]==table[rows[m][i]] for i in range(60))

# Spatial rotations preserving the checkerboards: even axis permutation,
# sign product +1. Number them to agree with the native frame table.
def rotate(n,k,s):
    return by(n[k:]+n[:k],s)

rotations = [[normals.index(rotate(n,k,s)) for n in normals]
             for k in range(3) for s in normals if prod(s)==1]
order = []
for frame in frames:
    r, = [r for r in rotations if all(colours[r[first[j]//9]]==frame[j] for j in range(24))]
    order.append(r)
assert len(set(map(tuple,order)))==12

# Other proper rotations swap two axes and have sign product -1.
swapped = [[normals.index(rotate((n[1],n[0],n[2]),k,s)) for n in normals]
           for k in range(3) for s in normals if prod(s)==-1]
assert len(set(map(tuple,order+swapped)))==24

def packed(values):
    return '0x'+bytes(values)[::-1].hex()

def table(name,values):
    return f'def {name} : Nat := '+packed(values)+'\n'

def matrix(name,values):
    return f'def {name} : Nat → Nat\n'+''.join(f'  | {i} => {packed(v)}\n' for i,v in enumerate(values))+'  | _ => 0\n'

owner = [first.index(j) if j in first else second.index(j) for j in range(72)]
kind = [0 if i<24 else 1 if i<36 else 2 for i in range(60)]
decode = [255]*64
for i in range(24,36):
    decode[(first[i]//9)*8+second[i]//9]=i
def display(t):
    return [t[i]//9 if 24<=i<36 else colours.index(i%36) if i%36<8 else 255 for i in range(60)]
tables = (matrix('stickerRow',moves)+matrix('orientation',order+swapped)
          +table('translation',translation)+table('reverseMap',[translation.index(i) for i in range(16)])
          +table('leftSite',first)+table('rightSite',second)+table('category',kind)
          +table('nativeColours',colours)+table('edgeCodes',decode)
          +table('siteOf',owner)+table('sideOf',[int(first[i]!=j) for j,i in enumerate(owner)])
          +table('leftColour',display(first))+table('rightColour',display(second)))
file = Path(__file__).resolve().parents[1]/'lean/Fto/StickerBridge.lean'
if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['--print']:
        print(tables,end='')
    else:
        assert tables in file.read_text()
