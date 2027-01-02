"""Explore the fixed subgroup of central inversion. Positive evidence only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from time import monotonic
from model import moves,identity,stabilizer,step,solved,require,group_actions,undo
from inverse_six_test import conjugate
from order_six import audit,targets,pilot
from run import fmt


def paired():
    matches=[]
    for p,c in stabilizer('-')[0]:
        dest=conjugate(p)
        if all(dest[i]%8!=i%8 and step(moves[i],moves[dest[i]])==step(moves[dest[i]],moves[i]) for i in range(16)):
            matches.append((p,c,dest))
    require(len(matches)==1,'inversion')
    p,c,t=matches[0]
    pairs=[(i,t[i]) for i in range(16) if i%8<t[i]%8]
    require(len(pairs)==8 and all(pairs[i+4]==tuple(j^8 for j in pairs[i]) for i in range(4)),'paired inverses')
    return p,c,pairs


def run(queue):
    p,c,pairs=paired()
    idx=[i for i,x in enumerate(queue) if step(c,step(x,p))==x]
    require(len(idx)==7668,'inversion count')
    actions=group_actions()
    rows=[solved,*[step(moves[i],moves[j]) for i,j in pairs],
          *(r for g in actions for r in g),*(queue[i] for i in idx)]
    data=f'11 {len(idx)}\n'+'\n'.join(' '.join(map(str,r)) for r in rows)+'\n'
    with TemporaryDirectory() as tmp:
        binary=Path(tmp)/'pair'
        subprocess.run(['c++','-O3','-std=c++17',Path(__file__).with_suffix('.cpp'),'-o',binary],check=True)
        start=monotonic()
        out=subprocess.check_output([binary],input=data,text=True)
        print('search seconds',round(monotonic()-start,3))
    lines=[]
    for line in out.splitlines():
        k,g,path=line.split()
        i=idx[int(k)]
        a,_=actions[int(g)]
        inv=bytes(a.index(j) for j in identity)
        rename=conjugate(inv)
        w=undo([rename[m] for ch in path for m in pairs[int(ch)]])
        lines.append(f'{i}\t{queue[i].hex()}\t{fmt(w)}')
    return lines



def close(queue,old,accepted):
    from inverse_six_test import partners,transfer
    links=partners(queue)
    rows=[]
    for i,w in accepted.items():
        if i in links and links[i][0] not in old and links[i][0] not in accepted:
            j,v=transfer(queue,i,w,links[i])
            rows.append(f'{j}\t{queue[j].hex()}\t{fmt(v)}')
    return accepted|audit(queue,rows)


def save(q,accepted,path):
    import gzip
    from hashlib import sha256
    data=gzip.compress(''.join(f'{i}\t{q[i].hex()}\t{fmt(w)}\n' for i,w in sorted(accepted.items())).encode(),mtime=0)
    require(audit(q,gzip.decompress(data).decode().splitlines())==accepted,'round trip')
    if path.exists():
        require(gzip.decompress(path.read_bytes())==gzip.decompress(data),'changed output')
    else:
        with path.open('xb') as f:f.write(data)
    print('verified',len(accepted),path,sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    from collections import Counter
    q=targets()
    old=pilot(q)
    accepted=audit(q,run(q))
    total=close(q,old,accepted)
    new={i:w for i,w in total.items() if i not in old}
    print('paired',len(accepted),'after transfer',len(total),'new',len(new),Counter(map(len,new.values())))
    save(q,new,Path(__file__).with_name('six_pairs.tsv.gz'))
