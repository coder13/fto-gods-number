"""ARM64 microbenchmark. Run python3 -B twist_transform.py."""
from model import corner_tree,group_actions,moves,identity
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

if __name__=='__main__':
    src=Path(__file__).resolve()
    with TemporaryDirectory(dir=src.parent,prefix='twist_transform_') as tmp:
        binary=Path(tmp)/'transform'
        subprocess.run(['c++','-std=c++17','-O3','-march=native',str(src.with_suffix('.cpp')),'-o',binary],check=True)
        data=b''.join([*sorted(corner_tree()),*moves,identity,*(p+c for p,c in group_actions())])
        subprocess.run([binary],input=data,check=True)
