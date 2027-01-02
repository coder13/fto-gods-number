"""Write the native move table consumed by the CPU beam prototypes."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'lower/h200'))
from model import solved,moves
if __name__=='__main__':
    Path(sys.argv[1]).write_bytes(solved+b''.join(moves))
