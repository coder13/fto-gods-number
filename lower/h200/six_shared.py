"""Explore both 31 and 32 on their common edge quotient, checking small full rows."""
import argparse
from array import array
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from model import require,solved,moves,step,undo,play,frames,group_actions
from six_graph import lift_rows
from six_lifts import translate,pose,inverted
from six_supergroup import CASES
from inverse_six_test import conjugate
from run import fmt
from twist_ball import key,ball
from twist_packed import model,decode


def write(tmp,cs):
    lifts=lift_rows()
    ids={x:i for i,x in enumerate(cs)}
    with (tmp/'model').open('ab') as f:
        f.write(b''.join(lifts))
        for h in lifts:
            p=pose(h[:24])
            r=array('H',(ids[b''.join(p[x[i:i+4]] for i in range(0,24,4))] for x in cs))
            require(len(set(r))==11520 and r.itemsize==2,'pose permutation')
            r.tofile(f)
    return lifts


def compare(tmp,lifts,cs):
    def primary(x):return x[24:36],x
    expected={min((key(translate(h,x)) for h in lifts[:8]),key=primary) for x in ball(4)[0]}
    data=(tmp/'shells').read_bytes()
    require(len(data)==20*len(expected),'row count')
    actual=set()
    for j in range(0,len(data),20):
        edge=data[j:j+12]
        v=int.from_bytes(data[j+12:j+20],'little')
        actual.add(decode(0,v,[(edge,None)],cs))
    require(expected==actual,'small quotient mismatch')
    print('full rows agree through radius 4',len(actual))


def recover(tmp,lifts,cs,control=0):
    from order_six import targets,audit
    if not control:
        q=targets()
        require(all(q[i]==x for i,x in CASES.items()),'target order')
    def project(x):
        return min((key(translate(h,x)) for h in lifts[:8]),key=lambda v:(v[24:36],v))
    def path(line):
        a=list(map(int,line.split()))
        require(a and len(a)%13==0,'path encoding')
        require(all(0<=v<(len(cs)<<48) for v in a[12::13]),'packed corner')
        return [decode(0,a[j+12],[(bytes(a[j:j+12]),None)],cs) for j in range(0,len(a),13)]
    def trace(x,rows):
        require(project(x)==rows[0],'translated row')
        w=[]
        for y in rows[1:]:
            m=next(m for m,p in enumerate(moves) if project(step(x,p))==y)
            x=step(x,moves[m])
            w.append(m)
        if not control:require(project(x)==solved,'expected root coset')
        return x,w
    lines=(tmp/(f'control{control}' if control else 'pairs')).read_text().splitlines()
    require(len(lines)%3==0,'truncated route')
    tested=False
    best={}
    for k in range(0,len(lines),3):
        i=int(lines[k])
        x,y=path(lines[k+1]),path(lines[k+2])
        h,a=trace(x[0],x)
        goal,b=trace(translate(CASES[i],x[0]),y)
        if control:
            if control==i and {x[-1]==solved,y[-1]==solved}=={True,False}:
                tested=True
            continue
        start=translate(inverted(goal),translate(CASES[i],h))
        p,_=next((p,c) for p,c in group_actions() if step(c,step(start,p))==q[i])
        w=[conjugate(p)[m] for m in [*undo(a),*b]]
        require(play(q[i],w) in frames,'wrong frame')
        audit(q,[f'{i}\t{q[i].hex()}\t{fmt(w)}'])
        print('verified',i,fmt(w),len(w))
        if i not in best or len(w)<len(best[i]):best[i]=w
    if control:require(tested,'missing replayed positive control')
    return best


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--threads',type=int,choices=range(1,7),default=3)
    p.add_argument('--radius',type=int,choices=range(4,10),default=7)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--even-next',action='store_const',const=1,dest='extra',default=0)
    g.add_argument('--two-next',action='store_const',const=2,dest='extra',
                   help='stream both next layers to test through twice the radius plus four')
    g.add_argument('--positive-only',action='store_const',const=3,dest='extra',
                   help='stream two layers and stop scheduling after both targets have a candidate')
    g.add_argument('--replay',type=Path,help='audit saved paths and compare with the published words')
    p.add_argument('--evidence',type=Path,help='new directory retaining raw paths even if replay fails')
    args=p.parse_args()
    if args.replay:
        from model import corner_tree
        with TemporaryDirectory() as name:
            tmp=Path(name)
            (tmp/'pairs').symlink_to(args.replay.resolve())
            best=recover(tmp,lift_rows(),sorted(corner_tree()))
            saved=Path(__file__).with_name('results')/'six-pair-22.tsv'
            require(set(best)==set(CASES),'incomplete paired replay')
            expected=''.join(f'{i}\t{x.hex()}\t{fmt(best[i])}\n' for i,x in CASES.items())
            require(expected==saved.read_text(),'published route mismatch')
        raise SystemExit(0)
    if args.evidence:args.evidence.mkdir()
    with TemporaryDirectory() as name:
        tmp=Path(name)
        exe=tmp/'shared'
        subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread',
                        Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        _,cs=model(tmp)
        lifts=write(tmp,cs)
        if args.evidence and args.extra:
            (tmp/'pairs').symlink_to((args.evidence/'pairs').resolve())
        subprocess.run([exe,str(args.radius),str(args.threads),str(args.extra)],cwd=tmp,check=True)
        compare(tmp,lifts,cs)
        for i in CASES:recover(tmp,lifts,cs,i)
        if args.extra and (tmp/"pairs").stat().st_size:recover(tmp,lifts,cs)
