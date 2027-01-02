"""Build and check the case 31/32 edge graph, without a state BFS.

Run python3 -B lower/h200/six_graph.py from the repo root. To integrate
with twist_packed.py, append b''.join(lift_rows()) to its model. Read
these as State lifts[16] and call sixgraph::Graph::build with the existing
ordinary edge table, moves (including identity), pos, col and lifts.
The first eight rows represent H modulo left pure recoloring. The next
eight rows act as t31 followed by the corresponding H representative.
"""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from model import solved,step,require
from six_supergroup import group,CASES,D,burnside,normal,translate,pure


def lift_rows():
    t=CASES[31]
    H,L=group(t)
    require(step(t,D)==CASES[32],'different body maps')
    reps={normal(h) for h in H}
    require(len(reps)==8 and solved in reps,'wrong factorization')
    first=[solved,*sorted(reps-{solved})]
    second=[translate(h,t) for h in first]
    for rows,expected in ((first,H),(second,L)):
        require({step(c,x) for c in pure for x in rows}==expected,'incomplete cosets')
    return first+second


def main():
    from twist_packed import model
    H,L=group(CASES[31])
    require(group(CASES[32])[0]==H,'different H')
    counts=burnside(H),burnside(L)
    require(counts==(52600,484),'Burnside count')
    print('Burnside edge orbits and target-fixed orbits',*counts,flush=True)
    with TemporaryDirectory() as name:
        path=Path(name)
        model(path)
        with (path/'model').open('ab') as f:
            f.write(b''.join(lift_rows()))
        exe=path/'probe'
        subprocess.run(['c++','-std=c++17','-O3',Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        subprocess.run([exe],cwd=path,check=True)


if __name__=='__main__':
    main()
