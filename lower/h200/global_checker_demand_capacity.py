"""Check a fixed-meeting obstruction by an independent count of normal paths."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run,PIPE
from tempfile import TemporaryDirectory

from family_wave_many import HERE,require

TRACE=HERE/'results/global-checker-demand-capacity.txt'
MEET=HERE/'results/global-checker-demand-meet.json'
MASS=48*369600**2*11520


def weights():
    line=TRACE.read_text().splitlines()[-1].split()
    require(line[:2]==['round','24'],'round')
    y={int(i):int(n) for i,n in (t.split('*') for t in line[6:])}
    require(len(y)==len(line)-6 and sum(y.values())==122,'dual weights')
    return y,tuple(map(int,line[2:6]))


def normal(radius):
    values=[1,16,208]
    while len(values)<=radius:values.append(12*sum(values[-2:]))
    return sum(values[:radius+1])


def verify(raw):
    y,(k,below,needed,above)=weights()
    caps=[]
    lim=left=right=edge_count=0
    for j,line in enumerate(raw.splitlines()):
        i,h,p,t=map(int,line.split())
        require(j==i and 0<h<=48 and 48%h==0 and min(p,t)>=0,'edge')
        left+=p
        right+=t
        edge_count+=48//h
        lim=max(lim,h*y.get(i,0))
        caps.append(h*p*t)
    require(len(caps)==416888 and edge_count==19958400 and
            left==normal(13) and right==sum(y.values())*normal(10),'independent mass')
    caps.sort(reverse=True)
    require((below,needed,above)==(sum(caps[:k-1]),MASS*sum(y.values()),sum(caps[:k]))
            and below<needed<=above,'capacity certificate')
    print('necessary meeting groups',k,'previous capacity',below,'demand',needed)
    print('maximum weight per position',lim)
    require(lim==150 and needed==9215469630259200000,'Lean mass')
    for t,expected in [(277697190389264928,1376977018420367088),
                       (274357750500056640,1467434058967462224)]:
        require(sum(max(0,x-t) for x in caps)==expected,'Lean threshold')
    for n in (26,k-1):
        gap=needed-sum(caps[:n])
        families=(gap+lim*48*11520-1)//(lim*48*11520)
        print(n,'groups, weighted deficit',gap,'families needing other routes at least',families)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,help='work directory from global_checker_demand_meet.py --run')
    parser.add_argument('--trace',action='store_true',help='repeat the 24 weight updates too')
    args=parser.parse_args()
    folder=args.folder.resolve()
    study=json.loads(MEET.read_text())
    require(sha256((folder/'scores').read_bytes()).hexdigest()==study['scores_sha256'],'scores')
    groups=[str(row['group']) for row in study['groups']]
    y,_=weights()
    with TemporaryDirectory() as d:
        def program(stem):
            exe=Path(d)/stem
            run(['c++','-std=c++17','-O3','-pthread','-march=native',
                 HERE/f'global_checker_demand_{stem}.cpp','-o',exe],check=True)
            return [exe,'model','bodies',str(study['families'])]
        data=''.join(f'{i} {n}\n' for i,n in y.items()).encode()
        cmd=program('rank')
        verify(run([*cmd,'--weights'],cwd=folder,input=data,stdout=PIPE,check=True).stdout)
        if args.trace:
            with (folder/'queue.bin').open('rb') as source:
                raw=run(cmd,cwd=folder,stdin=source,stdout=PIPE,check=True).stdout
            require(sha256(raw).hexdigest()==study['scores_sha256'],'rank replay')
            raw=run([*program('capacity'),'scores','24',*groups],
                    cwd=folder,stdout=PIPE,check=True).stdout
            require(raw==TRACE.read_bytes(),'arithmetic trace')
            print('exact trace matches')


if __name__=='__main__':
    main()
