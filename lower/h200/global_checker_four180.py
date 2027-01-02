"""Costed independent palette joins for the four-run shared180 schedule."""
from global_checker_shared180 import *
from global_checker_rectangle_membership import A,B,bank,sites
from global_checker_cells import transitions,HIST
from collections import Counter
from model import frames,undo
from time import perf_counter

def proj(s,z):return bytes(s[i] for i in z)
def mul(x,y):return y.translate(x+bytes(196))
other=tuple(i for i in range(36,60) if i not in sites)
def priced(faces,fn):
    co=transitions(range(24),faces)
    ed=transitions(range(24,36),faces)
    require((len(co),len(ed))==(11520,81),'sizes')
    dist=bytearray(933120)
    dist[0]=1
    parent=bytearray(933120)
    queue=[0]
    for n in queue:
        i,j=divmod(n,81)
        for h,(a,b) in enumerate(zip(co[i],ed[j])):
            y=a*81+b
            if not dist[y]:
                dist[y]=dist[n]+1
                parent[y]=h
                queue.append(y)
    require(Counter(dist)==Counter(dict(enumerate(HIST,1))),'costs')
    def idx(start,arcs):
        keys=[identity[start:24 if start==0 else 36]]
        for i,x in enumerate(keys):
            for j,k in enumerate(arcs[i]):
                if k==len(keys):
                    keys.append(bytes(x[h-start] for h in moves[faces[j//2]+8*(j%2)][start:start+len(x)]))
        return {x:i for i,x in enumerate(keys)}
    c,e=idx(0,co),idx(24,ed)
    q=bank(faces)
    fixed=other if faces==A else sites
    require(all(proj(x,fixed)==bytes(fixed) for x in q),'fixed sites')
    def table(i):
        t=play(identity,fn(i))
        return [(x,dist[c[x[:24]]*81+e[x[24:36]]]-1) for p in q for x in [mul(p,t)]]
    def recover(p):
        i,j=c[p[:24]],e[p[24:36]]
        w=[]
        while i or j:
            h=parent[81*i+j]
            w.append(faces[h//2]+8*(h%2))
            i,j=co[i][h^1],ed[j][h^1]
        w.reverse()
        require(play(identity,w)==p,'shortest physical representative')
        return w
    return table,recover

def halves(z,target,first,middle,last,end):
    lut={proj(mul(mul(solved,p),middle),z):(p,m) for p,m in first}
    require(len(lut)==11520,'injective')
    out=[]
    for q,n in last:
        key=proj(mul(target,inv(mul(q,end))),z)
        if key in lut:
            p,m=lut[key]
            out.append((m+n,p,q))
    return sorted(out)

def main(path):
    now=perf_counter()
    layouts_by_name=test(path)
    d=json.loads(Path(path).read_bytes())
    (a,ra),(b,rb)=priced(A,trits),priced(B,btrits)
    print('setup',perf_counter()-now)
    prior=[]
    for file in ('baseline.tsv','union-86609.tsv'):
        rows=set()
        data=(Path(path).parent/file).read_bytes()
        require(sha256(data).hexdigest()==['3c9f2d05969daea62d38de091c130f294d1e24bfa34561c7543fc976cbed55ab','982ebf42c11da6e4a467012651e4a6898d5a71f51912259e30421c9a8c11177b'][len(prior)],'prior')
        bodies=[bytes.fromhex(x) for group in d['groups'].values() for x in group]
        for line in data.decode().splitlines():
            t,c,r,w,_=line.split()
            state=play(frames[int(r)],undo([int(h,16) for h in w]))
            require(state[24:]==bodies[int(t)],'prior body')
            rows.add((int(t),state[:24]))
        prior.append(rows)
    receipts=[]
    for name,layouts in layouts_by_name.items():
        targets=[solved[:24]+bytes.fromhex(v) for v in d['groups'][name]]
        masks=[{} for _ in targets]
        for i,j,k,l,r in layouts:
            p,q,u,v=b(i),a(j),b(k),a(l)
            if name=='closure':
                y=mul(solved[:24]+bytes.fromhex(d['control']),inv(rotations[r]))
                caps=[]
                for fixed,x,z in [(halves(other,y,p,play(identity,trits(j)),u,play(identity,trits(l))),q,v),
                                  (halves(sites,y,q,play(identity,btrits(k)),v,identity),p,u)]:
                    hist=Counter(rw[0] for rw in fixed)
                    hx,hz=(Counter(m for _,m in group) for group in (x,z))
                    caps.append(sum(d0*d1*d2 for c0,d0 in hist.items() for c1,d1 in hx.items()
                                    for c2,d2 in hz.items() if c0+c1+c2<=23))
                print('panel caps',caps,'outside',d['denominator']-sum(caps))
            for h,t in enumerate(targets):
                y=mul(t,inv(rotations[r]))
                left=halves(other,y,p,play(identity,trits(j)),u,play(identity,trits(l)))
                right=halves(sites,y,q,play(identity,btrits(k)),v,identity)
                pairs=0
                for m,w,x in left:
                    for n,f,g in right:
                        if m+n>23:break
                        s=mul(mul(mul(mul(mul(solved,w),f),x),g),rotations[r])
                        require(s[24:]==t[24:],'full replay')
                        seq=rb(w)+ra(f)+rb(x)+ra(g)
                        require(len(seq)==m+n and play(solved,seq)==mul(s,inv(rotations[r])),'cost')
                        solve=undo([moves.index(mul(inv(rotations[r]),mul(mv,rotations[r]))) for mv in [moves[z] for z in seq]])
                        require(play(s,solve)==frames[r],'frame')
                        if len(solve)<len(masks[h].get(s[:24],range(24))):masks[h][s[:24]]=solve
                        pairs+=1
                print(name,h,r,len(left),len(right),pairs,len(masks[h]))
        print('union',name,[len(x) for x in masks])
        for h,mask in enumerate(masks):
            t=h+4*(name=='ordinary')
            for corner,word in sorted(mask.items()):
                receipts.append((t,(corner+targets[h][24:]).hex(),''.join(format(m,'x') for m in word),*((t,corner) in p for p in prior)))
    from extend23 import check
    for _,state,sol,*_ in receipts:check(bytes.fromhex(state),[int(x,16) for x in sol])
    print('prior intersections',*[sum(row[j] for row in receipts) for j in (3,4)])
    if len(sys.argv)>2:
        with open(sys.argv[2],'w') as out:
            for row in receipts:print(*row,sep='\t',file=out)
    print('total',perf_counter()-now)
if __name__=='__main__':main(sys.argv[1])
