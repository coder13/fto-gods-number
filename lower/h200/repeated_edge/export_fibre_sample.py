"""Export the fixed hash-selected 1/64 multi-witness fibre pilot."""
import argparse,hashlib,json,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import allow,moves,solved
from family_wave_mixed_incidence_verify import AS,BS

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);a=p.parse_args()
    if a.output.exists():p.error('fresh output')
    parts=(tuple(range(24,36)),tuple(AS),tuple(BS));codes=[]
    for part in (AS,BS):
        labels=sorted({solved[i] for i in part})
        codes.append(sum(labels.index(solved[i])<<(4*k) for k,i in enumerate(part)))
    trans=[[sum(part.index(m[i])<<(4*k) for k,i in enumerate(part)) for m in moves] for part in parts]
    inp='\n'.join(map(str,[6,*codes,*(x for row in trans for x in row),*allow,16]))
    t=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'sample'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'fibre_sample_export.cpp'),'-o',str(exe)],check=True)
        result=subprocess.check_output([exe,a.output.resolve()],input=inp,text=True)
    print(result.strip(), 'sha256',hashlib.sha256(a.output.read_bytes()).hexdigest(),'seconds',time.perf_counter()-t)
if __name__=='__main__':main()
