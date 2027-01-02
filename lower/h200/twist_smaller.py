"""Bound oriented midpoint proposals for exact quotient shells."""
from pathlib import Path
from tempfile import TemporaryDirectory
from io import StringIO
import subprocess
from pair_minimum import write_actions
from twist_middle import tables
from run import ways
from model import require

HERE=Path(__file__).resolve().parent


def main():
    with TemporaryDirectory() as tmp:
        def build(name):
            binary=Path(tmp)/name
            subprocess.run(['c++','-O3','-std=c++17',HERE/(name+'.cpp'),'-o',binary],check=True)
            return binary
        f=StringIO()
        write_actions(f)
        rows=subprocess.check_output([build('pair_minimum'),'--edge-census'],input=f.getvalue(),text=True)
        result=subprocess.check_output([build('twist_smaller')],input=tables()+rows,text=True)
    print('d normal fixed-extra orbit-bound index-proxy smaller-proxy loop-proxy trivial-proxy smaller-bound')
    print(result)
    for d,line in enumerate(result.splitlines()):
        depth,n,*_=map(int,line.split())
        require(depth==d and n==ways(-1,d),'normal count')


if __name__=='__main__':main()
