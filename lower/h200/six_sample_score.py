"""Heuristic comparison for the 31-35 sample using normal-word edge marginals.

Run python3 -B lower/h200/six_sample_score.py to reconstruct the ordinary
edge census in a temporary directory. The native pass verifies normal word totals
through depth 12 and models four possible schedules. The statistics assume
uniform independent corners and centers at fixed edge. Raw counts include
redundant walks. Shell counts approximate distinct states and use a rough
3 to 1 insertion vs probe cost. Both overestimate hits on some real bodies.
These scores only compare scheduling ideas.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,os
from model import moves,identity,group_actions
from twist_packed import model
from six_lifts import images
from six_supergroup import CASES
from run import ways
here=Path(__file__).resolve().parent
def main():
    rows=[*moves,identity,*(r for g in group_actions() for r in g),*sorted(images(CASES[31]),key=lambda x:x!=CASES[31])]
    with TemporaryDirectory(prefix='six_sample_score_') as name:
        reps=Path(name)/'edge-reps.tsv'
        edges,_=model(Path(name))
        with reps.open('w') as f:
            for edge,order in edges:
                print(''.join(format(j-24,'x') for j in edge),order,file=f)
        exe=Path(name)/'counts'
        subprocess.run(['c++','-O3','-std=c++17','-march=native',here/'six_sample_score.cpp','-o',exe],
                       env=dict(os.environ,TMPDIR=name),check=True)
        subprocess.run([exe,reps],input=b''.join(rows)+b' '.join(str(ways(-1,n)).encode() for n in range(13)),check=True)
if __name__=='__main__':main()
