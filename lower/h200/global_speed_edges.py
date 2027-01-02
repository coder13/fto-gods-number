"""Compute weighted edge-only distances on the CPU quotient graph."""
import argparse
import json
from pathlib import Path
import resource
import subprocess
from global_palette import source
from model import tables

HERE=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path)
    a=p.parse_args()
    if not a.work.is_dir():p.error('existing scratch directory required')
    resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
    s,sep,_=source(True).partition('int main(int argc,char** argv) try')
    if not sep:raise ValueError('main')
    cpp=a.work/'edge_bfs.cpp';exe=a.work/'edge_bfs'
    cpp.write_text('#ifdef __CUDACC__\n#error CPU only\n#endif\n'+s+
                   '\n#include "global_speed_edges.hpp"\n')
    (a.work/'model').write_bytes(tables())
    subprocess.run(['c++','-std=c++17','-O3','-march=native','-Wno-stringop-overflow',
                    '-I',str(HERE),str(cpp),'-o',str(exe)],check=True)
    r=subprocess.run([str(exe.resolve()),'model'],cwd=a.work,text=True,
                     stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    result=json.loads(r.stdout)
    result['excluded_fraction']={r:n/result['weighted_total']
                                 for r,n in result['excluded'].items()}
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
