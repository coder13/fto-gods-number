"""Create a strict allow-list archive for the authorized benchmark only."""
import argparse, hashlib, json, re, subprocess, sys, tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
H=HERE.parent
sys.path.insert(0,str(HERE))
import benchmark
from benchmark import ROOT as HROOT

def files():
    out=set()
    for mod in sys.modules.values():
        f=getattr(mod,'__file__',None)
        if f:
            p=Path(f).resolve()
            if p.is_file() and p.suffix=='.py' and p.is_relative_to(ROOT):out.add(p)
    for name in ('benchmark.py','producer.py','stage.py','scan.cpp','scan_replay.cu',
                 'plan.json','repeat-plan.json','source-plan-v2.json'):
        out.add(HERE/name)
    out.add(H/'family_wave_pipe_replay.hpp');out.add(H/'family_wave_device.hpp')
    dep=subprocess.check_output(['c++','-MM','-std=c++17','-pthread','family_wave_free_paths.cpp'],
                                cwd=H,text=True).replace('\\\n',' ')
    for name in dep.split(':',1)[1].split():
        p=(H/name).resolve()
        if p.is_relative_to(H) and p.is_file():out.add(p)
    for name in ['Data.lean','Generators.lean']:out.add(ROOT/'lean/Fto'/name)
    for name in ['model','control']:out.add(ROOT/'data/family-wave/strip/gpu/pipeline'/name)
    out.add(H/'results/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz')
    out.update((H/'results/global-checker-stripe-audit-v1/full').glob('dense-*.bin.gz'))
    return sorted(out)
def main():
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);a=p.parse_args()
    paths=files()
    assert len(paths)>40 and all(p.is_file() and not p.is_symlink() for p in paths)
    manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    with tarfile.open(a.archive,'w:xz',format=tarfile.GNU_FORMAT) as t:
        for p in paths:t.add(p,arcname=str(p.relative_to(ROOT)),recursive=False)
    a.archive.with_suffix(a.archive.suffix+'.manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(len(paths),a.archive.stat().st_size,hashlib.sha256(a.archive.read_bytes()).hexdigest())
if __name__=='__main__':main()
