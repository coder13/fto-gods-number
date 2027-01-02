"""Count a sound shortlex upper bound on single-checkerboard cosets."""
import argparse,json,subprocess,tempfile,time
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import identity,moves,allow,play,require
from global_checker_route import B
from family_wave_mixed_incidence_verify import components

def rank(w):return len(w),tuple((m%8,m//8) for m in w)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    p.add_argument('--terminal-depth',type=int,choices=(5,6),default=6)
    a=p.parse_args();assert not a.output.exists();t=time.perf_counter()
    core,trit=components(B)
    rules=set()
    def add(x,y):
        require(play(identity,x)==play(identity,y),'labelled identity')
        if rank(y)<rank(x):rules.add(tuple(x))
    for line in (HERE.parent/'results/global-checker-coset-labelled-rules.txt').read_text().splitlines():
        x,y=(tuple(int(c,16) for c in s) if s!='-' else () for s in line.split())
        add(x,y)
    for x,y in json.loads((HERE.parent/'results/global-checker-shortlex-rules.json').read_text()).items():
        add(tuple(int(c,16) for c in x),tuple(int(c,16) for c in y))
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);(d/'data').write_bytes(b''.join(list(moves)+list(core)+list(trit))+allow)
        (d/'rules').write_text(''.join(str(len(w))+' '+' '.join(map(str,w))+'\n' for w in sorted(rules)))
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'checker_coset_rules.cpp'),'-o',str(d/'count')],check=True)
        result=json.loads(subprocess.check_output([d/'count',d/'data',d/'rules',str(a.terminal_depth)],text=True))
    counts=result['accepted_by_depth']
    # Independently computed full coset BFS, depth 6, in the companion program.
    control=[1,8,96,1248,16080,205724,2623864][:a.terminal_depth+1]
    require(counts[:len(control)]==control,'shallow exact coset controls')
    N=31408133379194880000000
    result.update(terminal_depth=a.terminal_depth,labelled_rules=len(rules),exact_control=control,
        bounds=[dict(depth=d,cosets_upper=str(sum(counts[:d+1])),
                     fraction=2*933120*sum(counts[:d+1])/N) for d in (13,14,15)],
        seconds=time.perf_counter()-t,
        scope='Upper bound for either single-checkerboard suffix after <=d unrestricted turns. '
              'Labelled shortlex internal rules and bounded terminal coset rules. '
              'Unlimited suffix, no cross-side or coloured overlap subtracted. Native evidence.')
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='accepted_by_depth'},indent=2))
if __name__=='__main__':main()
