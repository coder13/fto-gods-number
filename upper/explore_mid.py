"""Small exact permutation-group order experiment, standard-library Schreier chain."""
import re, math, signal
from pathlib import Path
D=60
ID=bytes(range(D))
TAIL=bytes(range(D,256))
def mul(p,q): return q.translate(p+TAIL)
def inv(p):
    a=bytearray(D)
    for i,v in enumerate(p): a[v]=i
    return bytes(a)
def load():
    s=(Path(__file__).resolve().parents[1]/'lean/Fto/Data.lean').read_text()
    return [int(x,16).to_bytes(D,'little') for x in re.findall('0x[0-9a-f]+',s)][1:17]
def group(gens,base):
    # Incremental Schreier-Sims. At level i, generators fix earlier base points.
    levels=[[] for _ in base]
    trans=[{} for _ in base]
    invs=[{} for _ in base]
    def rebuild(i):
        b=base[i]
        tr={b:ID}
        todo=[b]
        for x in todo:
            for g in levels[i]:
                y=g[x]
                if y not in tr:
                    tr[y]=mul(g,tr[x])
                    todo.append(y)
        trans[i]=tr
        invs[i]={x:inv(p) for x,p in tr.items()}
    for i in range(len(base)): rebuild(i)
    def insert(g,start=0):
        for i in range(start,len(base)):
            x=g[base[i]]
            if x not in invs[i]:
                for j in range(i+1):
                    levels[j].append(g)
                    rebuild(j)
                return True
            g=mul(invs[i][x],g)
        assert g==ID, 'base incomplete'
        return False
    for g in gens: insert(g)
    # Schreier generators of point stabilizers; repeat after any insertion.
    while True:
        changed=False
        for i in reversed(range(len(base))):
            tr=trans[i]
            for x,t in list(tr.items()):
                for g in list(levels[i]):
                    y=g[x]
                    h=mul(invs[i][y],mul(g,t))
                    if h!=ID and insert(h,i+1):
                        changed=True
                        break
                if changed: break
            if changed: break
        if not changed: break
    return [len(t) for t in trans]
def kernel8():
    from collections import defaultdict, Counter
    moves=load()
    # All actions of length at most 4. A kernel word of length <=8 splits
    # as u v^-1 with u,v of length <=4 having identical corner+edge action.
    frontier=[ID]
    dist={ID:0}
    buckets=defaultdict(list)
    for d in range(5):
        print('depth',d,'new',len(frontier),flush=True)
        for p in frontier: buckets[p[:36]].append((p,d))
        if d<4:
            new=[]
            for p in frontier:
                for m in moves:
                    q=mul(p,m)
                    if q not in dist:
                        dist[q]=d+1
                        new.append(q)
            frontier=new
    kdist={ID:0}
    pairs=0
    for bucket in buckets.values():
        for p,dp in bucket:
            for q,dq in bucket:
                if dp+dq>8: continue
                r=mul(p,inv(q))
                assert r[:36]==ID[:36]
                pairs+=1
                kdist[r]=min(kdist.get(r,9),dp+dq)
    # A centre colour is its original face, each face has 3 sites.
    # Native site numbering centres 36..59 are groups of 3.
    cdist={}
    for p,d in kdist.items():
        c=bytes((v-36)//3 for v in p[36:])
        cdist[c]=min(cdist.get(c,9),d)
    print('bucket pairs',pairs,'kernel permutations',len(kdist),
          'kernel colour states',len(cdist),'hist',sorted(Counter(cdist.values()).items()))
    return cdist

def kernel9():
    from collections import defaultdict, Counter
    moves=load()[:8] + load()[8:]
    seen={ID}
    layer=[ID]
    buckets=defaultdict(list)
    for d in range(5):
        for p in layer: buckets[p[:36]].append((p,d))
        if d<4:
            nxt=[]
            for p in layer:
                for m in moves:
                    q=mul(p,m)
                    if q not in seen: seen.add(q); nxt.append(q)
            layer=nxt
    kernels={ID:0}; hits=0; n=0
    for p in layer:
        for m in moves:
            q=mul(p,m)
            if q in seen: continue
            n+=1
            for r,d in buckets.get(q[:36],()):
                hits+=1
                k=mul(q,inv(r))
                assert k[:36]==ID[:36]
                kernels[k]=min(kernels.get(k,10),5+d)
    col={}
    for p,d in kernels.items():
        c=bytes((v-36)//3 for v in p[36:])
        col[c]=min(col.get(c,10),d)
    print('depth-five word visits',n,'matches',hits,'kernel perms',len(kernels),
          'kernel colors',len(col),'hist',sorted(Counter(col.values()).items()))

def kernel10():
    # Stream depth five against a map from corner+edge action to distinct
    # full actions. A kernel word of length <=10 splits into u v^-1.
    from collections import Counter
    moves=load()
    seen={ID}
    layer=[ID]
    for d in range(4):
        nxt=[]
        for p in layer:
            for m in moves:
                q=mul(p,m)
                if q not in seen: seen.add(q); nxt.append(q)
        layer=nxt
    # Depth <=4 has unique projected action in this experiment.
    proj={p[:36]:p for p in seen}
    assert len(proj)==len(seen)
    del seen
    extras={}
    kernel={ID}
    visits=0
    for p in layer:
        for m in moves:
            q=mul(p,m)
            k=q[:36]
            prev=proj.get(k)
            if prev is None:
                proj[k]=q
            elif prev!=q:
                for r in [prev]+extras.get(k,[]):
                    z=mul(q,inv(r))
                    assert z[:36]==ID[:36]
                    kernel.add(z)
                    kernel.add(inv(z))
                others=extras.setdefault(k,[])
                if q not in others: others.append(q)
            visits+=1
    col={bytes((v-36)//3 for v in p[36:]) for p in kernel}
    print('depth-five visits',visits,'projected actions',len(proj),
          'nontrivial collision buckets',len(extras),'kernel perms <=10',len(kernel),
          'kernel colours <=10',len(col))
    return kernel

def kernel11():
    # Stream length six against all actions through five. Each pair with
    # equal corner+edge action supplies a kernel action of length <=11.
    from collections import defaultdict
    moves=load()
    seen={ID}
    layer=[ID]
    for d in range(5):
        nxt=[]
        for p in layer:
            for m in moves:
                q=mul(p,m)
                if q not in seen: seen.add(q); nxt.append(q)
        layer=nxt
    proj={}
    extra=defaultdict(list)
    kernel={ID}
    for p in seen:
        k=p[:36]
        if k in proj:
            r=proj[k]
            if p!=r:
                for t in [r]+extra[k]:
                    z=mul(p,inv(t)); kernel.add(z); kernel.add(inv(z))
                extra[k].append(p)
        else: proj[k]=p
    hits=0
    for p in layer:
        for m in moves:
            q=mul(p,m)
            k=q[:36]
            r=proj.get(k)
            if r is not None and q!=r:
                hits+=1
                for t in [r]+extra.get(k,[]):
                    z=mul(q,inv(t)); kernel.add(z); kernel.add(inv(z))
            if len(kernel)>200000:
                raise RuntimeError('stopping at 200000 kernel actions')
    col={bytes((v-36)//3 for v in p[36:]) for p in kernel}
    print('depth-five states',len(seen),'depth-six matches',hits,
          'kernel perms <=11',len(kernel),'kernel colours <=11',len(col))
    return len(col)

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--kernel', choices=('8','9','10','11'))
    parser.add_argument('faces', nargs='*', type=int)
    args = parser.parse_args()
    signal.alarm(90)
    if args.kernel:
        {'8': kernel8, '9': kernel9, '10': kernel10, '11': kernel11}[args.kernel]()
    else:
        moves = load()[:8]
        faces = args.faces or list(range(8))
        sizes = group([moves[i] for i in faces], list(range(60)))
        corner = math.prod(sizes[:24])
        corner_edge = math.prod(sizes[:36])
        centers = math.prod(sizes[36:])
        print('faces',faces,'labelled order',math.prod(sizes),
              'corner image',corner,'corner+edge image',corner_edge,
              'centre kernel',centers)
        if len(faces) == 8:
            from math import factorial
            assert corner == 11520
            assert corner_edge == corner * factorial(12)//2
            assert centers == (factorial(12)//2)**2
            colourings = factorial(12)//factorial(3)**4
            physical = corner_edge * colourings**2
            print('fixed-frame physical states',physical,
                  'up to 12 rotations',physical//12)
