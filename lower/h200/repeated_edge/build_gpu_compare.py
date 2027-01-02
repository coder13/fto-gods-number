"""Build the narrow two-dataset GPU comparison locally. No network operations."""
import argparse,gzip,hashlib,json,shutil,subprocess,tarfile,tempfile,time
from pathlib import Path
import producer as R
from model import step,play
from extend23 import inverse

HERE=Path(__file__).resolve().parent
IDS=(248862,99549)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path)
    p.add_argument('--tokens',type=int,default=1000000);a=p.parse_args()
    assert 0<a.tokens<=1000000 and not a.archive.exists()
    t=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp); (root/'repeated_edge').mkdir()
        for name in ['family_wave_device.hpp','family_wave_pipe_replay.hpp']:
            shutil.copyfile(HERE.parent/name,root/name)
        shutil.copyfile(HERE/'scan_replay.cu',root/'repeated_edge/scan_replay.cu')
        shutil.copyfile(HERE/'gpu_compare_runner.py',root/'gpu_compare_runner.py')
        exe=root.parent/('fto-oracle-'+root.name)
        try:
            subprocess.run(['c++','-x','c++','-O3','-std=c++17',str(root/'repeated_edge/scan_replay.cu'),'-o',str(exe)],check=True)
            cases={}
            for idx in IDS:
                z=R.BY_ID[idx];q=bytes(24+((z['edge']>>(4*i))&15) for i in range(12))
                lane=0;tr=0;a0=R.LANES[lane];tw=[]
                g=play(bytes(24)+q+bytes(24),[a0]+tw)[24:36]
                e,h=min((bytes(c[g[i-24]] for i in p0[24:36]),h) for h,(p0,c) in enumerate(R.ACTIONS))
                bs=R.bodies(e,20261231+idx)
                face,h,targets,rows,q,tind=R.setup_job((idx,lane,tr),bs)
                case=root/str(idx);case.mkdir()
                data=bytearray(b''.join(R.moves+R.frames)+b''.join(R.END.core))
                for _ in range(2):data+=bytes([face])+R.END.trit[tind]+q+b''.join(rows)
                (case/'input.bin').write_bytes(data)
                src=R.SRC/f'g{idx}.right'
                assert R.sha(src)==z['raw']
                with src.open('rb') as f:(case/'tokens.bin').write_bytes(f.read(8*a.tokens))
                subprocess.run([str(exe),str(case/'input.bin'),'0',str(case/'tokens.bin'),str(case/'oracle.txt')],check=True)
                verified=0
                for line in (case/'oracle.txt').read_text().splitlines():
                    bank,tok,k,core=map(int,line.split())
                    assert bank==0
                    tail=R.END.path(81*core+tind)
                    frame,orig,word=R.fold(tok,face,lane,tail)
                    assert R.play(R.frames[frame],orig)[24:36]==q
                    pos=R.play(R.frames[frame],orig+[face]+tail)
                    assert R.play(R.frames[frame],word)==pos and pos[24:]==rows[k]
                    perm,col=R.ACTIONS[h];y=R.step(col,R.step(pos,perm))
                    assert y[24:]==targets[k][1]
                    if len(word)<=23:
                        R.check(y,R.rename(perm,R.undo(word)));verified+=1
                cases[str(idx)]={'verified_positive_rows':verified,'tokens':(case/'tokens.bin').stat().st_size//8,
                                 'input_sha256':sha(case/'input.bin'),'tokens_sha256':sha(case/'tokens.bin'),
                                 'oracle_sha256':sha(case/'oracle.txt'),'oracle_rows':sum(1 for _ in (case/'oracle.txt').open())}
            manifest={'cases':cases,'scope':'two approved dataset prefixes; duplicated input bank used only for scanner layout'}
            (root/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
            with tarfile.open(a.archive,'w:xz',preset=3) as tar:
                for f in sorted(root.rglob('*')):
                    if f.is_file():tar.add(f,arcname=str(f.relative_to(root)),recursive=False)
        finally:exe.unlink(missing_ok=True)
    print(json.dumps(dict(bytes=a.archive.stat().st_size,sha256=sha(a.archive),seconds=time.perf_counter()-t,cases=cases),indent=2))
if __name__=='__main__':main()
