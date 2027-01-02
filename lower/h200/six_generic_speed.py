"""Offline A/B of compact right indices against the frozen edge-66 hits."""
from six_generic import HERE,write_model
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess,json,gzip
from model import require
def main():
    root=HERE/'results/six-generic'
    m=json.loads((root/'manifest.json').read_text())
    with TemporaryDirectory(dir=HERE,prefix='six_generic_speed_') as d:
        tmp=Path(d)
        source=tmp/'speed.cpp'
        # The generic worker embeds another renamed main. Use its complete
        # implementation up to its own driver, without editing that worker.
        pre,sep,_=(HERE/'six_generic.cpp').read_text().partition('int main(int argc,char** argv){')
        require(sep,'generic worker entry')
        source.write_text(pre+'\n#include "six_generic_speed.hpp"\n')
        exe=tmp/'speed'
        subprocess.run(['c++','-I',HERE,'-O3','-march=native','-pthread','-std=c++17',source,'-o',exe],check=True)
        orient=write_model(tmp,[bytes.fromhex(s) for s in m['bases']])
        require(orient==tuple(m['orient']),'orientation')
        subprocess.run([exe],cwd=tmp,check=True)
        expected=[[],[]]
        for s in gzip.decompress((root/'matches.tsv.gz').read_bytes()).decode().splitlines():
            i,*row=s.split()
            expected[int(i)].append(' '.join(row))
        for t in range(2):
            require((tmp/f'hits{t}').read_text().splitlines()==expected[t],'frozen route mismatch')
        print('all frozen paths identical')
if __name__=='__main__':main()
