"""Build the shared-query experiment's three caps without editing the existing worker."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

from model import ROOT,require


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--deps',type=Path,default=ROOT/'upper/target/release/deps')
    args=p.parse_args()
    def library(name):
        return max(args.deps.glob(f'lib{name}-*.rlib'),key=lambda f:f.stat().st_mtime_ns)
    args.dest.mkdir(parents=True,exist_ok=True)
    source=(ROOT/'upper/target_cpu.rs').read_text()
    require(source.count('max_length: Some(23)')==source.count('sol.len() <= 23')==1,
            'unexpected helper source')
    with TemporaryDirectory() as tmp:
        for k in [21,22,23]:
            exe=args.dest/f'cpu{k}'
            require(not exe.exists(),'output exists')
            path=Path(tmp)/f'trial{k}.rs'
            path.write_text(source.replace('max_length: Some(23)',f'max_length: Some({k})')
                            .replace('sol.len() <= 23',f'sol.len() <= {k}'))
            subprocess.run(['rustc','--edition=2021','-O','-Clto=fat','-Cpanic=abort',
                            '-L',f'dependency={args.deps}',
                            '--extern',f'omelettehedron={library("omelettehedron")}',
                            '--extern',f'rayon={library("rayon")}',path,'-o',exe],check=True)


if __name__=='__main__':
    main()
