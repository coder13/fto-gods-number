"""Compare the lifted transposed join with all framed words at small radius."""
from six_mixed_probe import HERE,model,group_actions,action,pose,rotations,step,require
from six_lifts import images
from pathlib import Path
from array import array
from tempfile import TemporaryDirectory
import subprocess,argparse

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shell',action='store_true')
    args=parser.parse_args()
    raw=(HERE/'results/six-mixed/10610/words.tsv').read_text().splitlines()
    t,=(bytes.fromhex(s.split()[1]) for s in raw if s.startswith('10614\t'))
    with TemporaryDirectory(dir=HERE,prefix='six_incidence_') as name:
        tmp=Path(name)
        exe=tmp/'test'
        subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread',HERE/'six_incidence.cpp','-o',exe],check=True)
        _,cs=model(tmp)
        ci={x:i for i,x in enumerate(cs)}
        with (tmp/'model').open('ab') as f:
            f.write(b''.join(rotations))
            f.write(b''.join(action(p,c) for p,c in group_actions()))
            f.write(t)
            for i in images(t):
                f.write(i)
                table=pose(i[:24])
                array('H',(ci[b''.join(table[c[j:j+4]] for j in range(0,24,4))] for c in cs)).tofile(f)
        tokens=(HERE/'results/six-mixed/10610/matches').read_text().splitlines()
        r,=(s.split()[-1] for s in tokens if s.split()[0]=='10614')
        subprocess.run([exe,r] if args.shell else [exe],cwd=tmp,check=True)
if __name__=='__main__':main()
