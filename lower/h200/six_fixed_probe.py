from six_pair_search import *
from model import allow
from run import parse
from collections import Counter


def discover(depth):
    p,c,pairs=paired()
    data=[solved,p,c,*moves,allow,conjugate(p),[depth]]
    with TemporaryDirectory() as tmp:
        binary=Path(tmp)/'probe'
        subprocess.run(['c++','-O3','-std=c++17',Path(__file__).with_suffix('.cpp'),'-o',binary],check=True)
        out=subprocess.check_output([binary],input='\n'.join(' '.join(map(str,x)) for x in data)+'\n',text=True)
    return [(parse(a),int(b)) for a,b in map(str.split,out.splitlines())]


if __name__=='__main__':
    import sys
    rows=discover(int(sys.argv[1]))
    print(Counter((len(a),b) for a,b in rows))
    print(rows[:4])

def novel(probes):
    from twist_radius_bound import key
    from model import play
    p,c,pairs=paired()
    known={key(solved)}
    frontier=[solved]
    for d in range(6):
        layer=[]
        for x in frontier:
            for w in pairs:
                y=play(x,w)
                k=key(y)
                if k in known: continue
                layer.append(y)
                known.add(k)
        frontier=layer
    new=[]
    for w,b in sorted(probes,key=lambda v:len(v[0])):
        y=play(solved,w)
        require(step(c,step(y,p))==y,'fixed state')
        k=key(y)
        if k in known: continue
        known.add(k)
        new.append((w,b))
    return new
