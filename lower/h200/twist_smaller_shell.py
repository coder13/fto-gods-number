"""Small exact-shell check of occupancy ordering and corner filtering."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from twist_packed import model

if __name__=='__main__':
    with TemporaryDirectory() as td:
        tmp=Path(td)
        model(tmp)
        exe=tmp/'smaller'
        subprocess.run(['c++','-std=c++17','-O3','-pthread',Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        subprocess.run([exe],cwd=tmp,check=True)
