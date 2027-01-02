"""No new words. Measure provisional bit coverage on two sample partitions."""
from six_generic import HERE,write_model
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess,json,gzip
from model import require
from palette_ledger import PaletteLedger

def source():
    pre=(HERE/'six_generic.cpp').read_text().split('int main(int argc,char** argv){')[0]
    speed=(HERE/'six_generic_speed.hpp').read_text().split('void compare(')[0]
    speed=speed.replace('Results *res','Provisional *res')
    speed=speed.replace('res[t].record(t,j,pathword(x,8,path),pathword(y,8,p),raw==(z&MASK));','res[t].accept(t,j,x,path,y,p,raw,z);')
    speed=speed.replace('return (key*0x9e3779b97f4a7c15ULL);','L z=(key^(key>>23))*0x9e3779b97f4a7c15ULL;return z^(z>>32);')
    speed=speed.replace('    static U block(L h){return (h>>18)&((1<<19)-1);}', '    U block(L h)const{return (h>>18)&(bits.size()-1);}')
    speed=speed.replace('bits.assign(1<<19,0);','bits.assign(n/8,0);')
    return pre+'\n#include "six_generic_growth.hpp"\n'+speed+'\n#include "six_generic_growth_driver.hpp"\n'

def main():
    root=HERE/'results/six-generic'
    m=json.loads((root/'manifest.json').read_text())
    with TemporaryDirectory(dir=HERE,prefix='six_generic_growth_') as d:
        tmp=Path(d)
        cpp=tmp/'counts.cpp'
        cpp.write_text(source())
        exe=tmp/'counts'
        subprocess.run(['c++','-I',HERE,'-O3','-march=native','-pthread','-std=c++17',cpp,'-o',exe],check=True)
        bases=[bytes.fromhex(s) for s in m['bases']]
        orient=write_model(tmp,bases)
        require(orient==tuple(m['orient']),'orientation')
        banks=[PaletteLedger(b[24:]) for b in bases]
        from run import parse
        records=gzip.decompress((root/'words.tsv.gz').read_bytes()).decode().splitlines()
        raw=gzip.decompress((root/'matches.tsv.gz').read_bytes()).decode().splitlines()
        for s,line in zip(records,raw,strict=True):
            x,w=s.split()
            require(banks[int(line[0])].offer(bytes.fromhex(x),parse(w)),'bad frozen row')
        (tmp/'reference').write_bytes(b''.join(b.mask for b in banks))
        subprocess.run([exe],cwd=tmp,check=True)
if __name__=='__main__':main()
