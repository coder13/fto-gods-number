"""Count disjoint length-limited two-sided checkerboard constructions."""
import argparse, subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from model import solved,moves,rotations
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--depth',type=int,choices=range(8),default=3)
    p.add_argument("--mass",action="store_true")
    p.add_argument("--rotate",action="store_true")
    args=p.parse_args()
    if args.rotate and not args.mass:p.error("--rotate needs --mass")
    if args.depth>5+args.mass+args.rotate:p.error("depth exceeds selected mode")
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'volume'
        subprocess.run(['c++','-std=c++17','-march=native','-O3',Path(__file__).with_name("six_axis_mass.cpp" if args.mass else "six_axis_volume.cpp"),'-o',exe],check=True)
        subprocess.run([exe,str(args.depth)]+([str(int(args.rotate))] if args.mass else []),input=solved+b''.join(moves+rotations),check=True)
if __name__=='__main__':main()
