"""Capacity of five alternating runs, conditioned on a specific edge."""
from global_checker_shared180 import actions,compose,edge,inv,test
from global_checker_four180 import priced,A,B,trits,btrits,require,rotations,solved
from collections import Counter
from pathlib import Path
import sys,json,time

def layouts(g,h,target):
    zinv=list(map(inv,g))
    front={compose(x,y):(i,j) for i,x in enumerate(g) for j,y in enumerate(h)}
    require(len(front)==81**2,'unique front')
    for r,frame in enumerate(rotations):
        end=compose(target,inv(edge(frame)))
        for m,x in enumerate(g):
            s=compose(end,inv(x))
            for l,y in enumerate(h):
                t=compose(s,inv(y))
                for k,z in enumerate(g):
                    f=front.get(compose(t,zinv[k]))
                    if f is not None:
                        yield (*f,k,l,m,r)

def cap(hist,row):
    poly=[1]+[0]*23
    for j,k in enumerate(row[:-1]):
        poly=[sum(poly[n-d]*v for d,v in hist[j%2][k].items() if 0<d<=n) for n in range(24)]
    return sum(poly)

def main(path):
    start=time.monotonic()
    four=test(path)
    groups=json.loads(Path(path).read_bytes())['groups']
    g=[actions(trits),actions(btrits)]
    hist=[]
    for faces,fn in ((A,trits),(B,btrits)):
        table,_=priced(faces,fn)
        hist.append([Counter(cost for _,cost in table(i)) for i in range(81)])
    size=369600**2*11520
    for name,rows in groups.items():
        target=edge(solved[:24]+bytes.fromhex(rows[0]))
        total=sum(cap(hist[::-1],row) for row in four[name])
        print(name,'four',total)
        for i in range(2):
            paths=list(layouts(g[i],g[1-i],target))
            vals=[]
            for row in paths:
                s=edge(solved)
                for j,k in enumerate(row[:-1]):s=compose(s,g[(i+j)%2][k])
                require(compose(s,edge(rotations[row[-1]]))==target,'replay')
                vals.append(cap(hist[i:]+hist[:i],row))
            print(name,'AB'[i],len(paths),sum(v>0 for v in vals),sum(vals))
            total+=sum(vals)
        print(name,total,size,total/size,'missing at least',max(0,size-total))
    print('seconds',time.monotonic()-start)
if __name__=='__main__':main(sys.argv[1])
