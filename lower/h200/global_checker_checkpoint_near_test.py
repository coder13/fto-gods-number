"""Independent exhaustive small-depth control for the centre checkpoint census."""
import json,subprocess,tempfile
from pathlib import Path
from global_checker_checkpoint_near import HERE,levels,setup_centres
from model import identity,moves,solved,step,require

def main():
    # Full unpruned move tree, including non-normal scrambles.
    centres=[s for level in levels(2) for s,_ in level]
    found=[{c:set() for c in centres} for _ in range(2)]
    wanted=set(centres)
    def visit(p,d):
        c=step(solved,p)[36:]
        if c in wanted:
            found[1][c].add(p[:36])
            if d<4:found[0][c].add(p[:36])
        if d<4:
            for m in moves:visit(step(p,m),d+1)
    visit(identity,0)
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'count'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'global_checker_checkpoint_near.cpp'),
                        '-o',str(exe)],check=True)
        counts=json.loads(subprocess.check_output([exe],input=setup_centres(centres,2,2),text=True))
    expected=[[len(found[k][c]) for k in range(2)] for c in centres]
    require(counts==expected,'unpruned direct census mismatch')
    print('Passed independent unpruned depth 3/4 control for',len(centres),'centre representatives')

if __name__=='__main__':main()
