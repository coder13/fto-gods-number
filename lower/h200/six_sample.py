"""Search monochromatic bodies sharing their edge permutation by sampling ordinary quotient buckets.

Positives only. No completeness is implied by any number of sampled buckets.
Use --control to plant the identity. Real results need a fresh evidence folder.
"""
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import subprocess
from model import frames,rotations,require,play,solved,undo,group_actions,step,identity
from inverse_six_test import conjugate
from six_lifts import pose,translate,images
from six_supergroup import validate
from twist_packed import model,trace,decode
from twist_ball import key
from order_six import targets,audit,fmt


def lifted(rows):
    # Stable across command-line permutations. The frozen run used 33 first.
    first=rows[min(rows)]
    variants=[]
    for x in sorted(images(first)):
        p,c=next((p,c) for p,c in group_actions() if step(c,step(first,p))==x)
        batch={i:step(c,step(t,p)) for i,t in rows.items()}
        require(len({t[24:] for t in batch.values()})==1,'lift requires common body')
        variants.append((p,batch))
    require(len(variants)==8,'incomplete lifts')
    return variants


def write(tmp,rows,cs,extra=False):
    index={c:i for i,c in enumerate(cs)}
    with (tmp/'model').open('ab') as f:
        if not extra:array('I',[len(rows)]).tofile(f)
        for i,x in rows.items():
            validate(x)
            array('I',[i]).tofile(f)
            f.write(x)
            p=pose(x[:24])
            a=array('H',(index[b''.join(p[c[j:j+4]] for j in range(0,24,4))] for c in cs))
            require(a.itemsize==2 and len(set(a))==len(cs),'corner permutation')
            a.tofile(f)


def replay(path,depth,q,indices,edges,cs,variants=None):
    def decode_path(line,n):
        a=list(map(int,line.split()))
        require(len(a)==2*(n+1),'path length')
        require(all(0<=e<len(edges) for e in a[::2]) and
                all(0<=v<(len(cs)<<48) for v in a[1::2]),'path coordinate')
        return [decode(e,v,edges,cs) for e,v in zip(a[::2],a[1::2],strict=True)]
    lines=path.read_text().splitlines()
    require(len(lines)%3==0,'partial match')
    records=[]
    for j in range(0,len(lines),3):
        label=list(map(int,lines[j].split()))
        require(len(label)==2 or (not variants and len(label)==1),'match label')
        i=label[0]
        index=label[1] if len(label)==2 else 0
        require(0<=index<(len(variants) if variants else 1),'lift index')
        p,batch=variants[index] if variants else (identity,q)
        require(i in indices,'unrequested target')
        first=decode_path(lines[j+1],depth+2)
        second=decode_path(lines[j+2],depth+3)
        x=first[0]
        y=translate(batch[i],x)
        require(key(y)==second[0],'unrelated halves')
        goal,a=trace(x,first)
        _,b=trace(y,second)
        # T(x) undo(a) is not the start. T(goal) undo(a) is T(x).
        # Undo the rotation of that starting frame on the joined word.
        r=rotations[frames.index(goal)]
        inv=bytes(r.index(k) for k in range(60))
        rename=conjugate(inv)
        w=[rename[m] for m in [*undo(a),*b]]
        require(play(batch[i],w) in frames,'lifted replay')
        rename=conjugate(bytes(p.index(j) for j in identity))
        w=[rename[m] for m in w]
        require(play(q[i],w) in frames,'sample native replay')
        records.append(f'{i}\t{q[i].hex()}\t{fmt(w)}\n')
    accepted=audit(q,records)
    print('verified',[(i,len(w)) for i,w in accepted.items()] if len(accepted)<25 else len(accepted),flush=True)
    return ''.join(sorted(records,key=lambda line:int(line.split()[0])))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('ids',type=int,nargs='*')
    parser.add_argument('--control',action='store_true')
    parser.add_argument('--radius',type=int,choices=range(5,10),default=9)
    parser.add_argument('--threads',type=int,choices=range(1,7),default=4)
    parser.add_argument('--buckets',type=int,default=512)
    parser.add_argument('--start',type=int,default=0)
    parser.add_argument('--balanced',action='store_true',help='rank by estimated intersections per cost')
    parser.add_argument('--lifts',action='store_true',help='reuse left rows across eight lifts of one body')
    parser.add_argument('--replay',action='store_true')
    args=parser.parse_args()
    require(not (args.control and args.lifts),'identity has only one lift')
    require(bool(args.ids)!=args.control and len(args.ids)==len(set(args.ids)),'supply unique IDs or --control')
    require(0<args.buckets<=416888 and 0<=args.start<416888,'range')
    q=[solved] if args.control else targets()
    indices=[0] if args.control else args.ids
    require(all(0<=i<len(q) for i in indices) and len({q[i][24:36] for i in indices})==1 and
            len({q[i][36:] for i in indices})<=4,'one edge permutation and at most four center maps')
    rows={i:q[i] for i in indices}
    variants=lifted(rows) if args.lifts else []
    dest=args.dest.resolve()
    if not args.replay:dest.mkdir()
    with TemporaryDirectory() as name:
        tmp=Path(name)
        edges,cs=model(tmp)
        if not args.replay:
            write(tmp,rows,cs)
            for _,batch in variants:write(tmp,batch,cs,True)
            exe=tmp/'sample'
            subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread',
                            Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
            (tmp/'matches').symlink_to(dest/'matches')
            subprocess.run([exe,str(args.radius),str(args.threads),str(args.buckets),str(args.start),str(int(args.balanced))],cwd=tmp,check=True)
        result=replay(dest/'matches',args.radius,q,indices,edges,cs,variants)
        if args.control:require(bool(result),'missing identity control')
        if args.replay:require(result==(dest/'words.tsv').read_text(),'stale word bank')
        else:
            with (dest/'words.tsv').open('x') as f:f.write(result)


if __name__=='__main__':main()
