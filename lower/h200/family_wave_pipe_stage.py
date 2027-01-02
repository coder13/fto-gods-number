"""Recreate the fixed disjoint-slice panel and prepare an allow-listed archive."""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import subprocess
import tarfile
from family_wave_device_stage import HERE,SOURCES,stage,require

TESTS=HERE/'results/family-wave/pipeline'


def rows(d):
    logs=(d/'oracle.log').read_text()
    if (d/'oracle2.log').exists():
        part=(d/'oracle2.log').read_text()
        logs=logs.split('group 106284\n')[0]+part
    raw=logs.splitlines()
    out={}
    for line in raw:
        if line.startswith('group '):
            key=line.split()[1]
            out[key]=[]
        if line.startswith('base '):
            dig=int(line.split()[1])
        if line.startswith('lane '):
            v=line.split()
            fields=dict(zip(v[::2],v[1::2]))
            out[key].append('lane {lane} blocks {blocks} old {old} gaps {gaps} '.format(**fields)
                +f"digest {dig} new {fields['new']} repaired {fields['repaired']} checksum {fields['digest']}")
    return out


def panel(d):
    trials=rows(d)
    plan=[]
    edgekeys=list(map(int,(d/'edgekeys').read_text().split()))
    model=(d/'model').read_bytes()
    offset=len(model)-60*(12+576+4)-13*416888
    slices=iter((d/'slices').read_text().splitlines())
    used=set()
    for index,line in enumerate((d/'cases').read_text().splitlines()):
        key,n,h,level,_=line.split()
        src=d/('g'+key+'.right')
        require(len(trials[key])==8 and src.stat().st_size==8*int(n),'list')
        actual=bytes(24+((edgekeys[index]>>(4*j))&15) for j in range(12))
        p=offset+int(key)*13
        require(model[p:p+12]==actual and model[p+12]==int(h),'edge')
        keep=[]
        for i in range(8):
            count=0
            for _ in range(81):
                k,e,a=next(slices).split()
                require(k==key and model[offset+int(e)*13+12]==int(a),'slice')
                count+=int(e not in used and a=='1')
                used.add(e)
            require(count>=72,'overlap')
            keep.append(count)
        plan.append(dict(id=int(key),count=int(n),order=int(h),tier=level,edge=edgekeys[index],
                         raw=sha256(src.read_bytes()).hexdigest(),fresh=keep,lanes=trials[key],
                         proof=sha256((d/('oracle'+key)).read_bytes()).hexdigest()))
    require(len(plan)==14 and next(slices,None) is None,'panel')
    (d/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    return plan


def package(d):
    plan=panel(d)
    files=[name for name in SOURCES if name!='family_wave_device_bench.py']+[
        'family_wave_pipe_replay.hpp','family_wave_pipe_host.cpp','family_wave_pipe.cu',
        'family_wave_pipe_bench.py']
    for name in files:
        if name!='six_lifted_shell.cpp':
            (d/name).write_bytes((HERE/name).read_bytes())
    expected=(TESTS/'plan.json')
    if expected.exists():
        require(plan==json.loads(expected.read_text()),'changed reference')
    with tarfile.open(d/'payload.tar.xz','w:xz',format=tarfile.GNU_FORMAT) as f:
        for name in files+['model','physical','control','plan.json','ties.bin']:
            require((d/name).is_file() and not (d/name).is_symlink(),'unsafe source')
            f.add(d/name,arcname=name,recursive=False)
    p=d/'payload.tar.xz'
    print('archive',p.stat().st_size,sha256(p.read_bytes()).hexdigest())


def reproduce(d):
    stage(d)
    (d/'family_wave_pipe_replay.hpp').write_bytes((HERE/'family_wave_pipe_replay.hpp').read_bytes())
    def compile_one(tag):
        name='family_wave_pipe_'+tag+'.cpp'
        (d/name).write_bytes((HERE/name).read_bytes())
        subprocess.run(['c++','-O3','-std=c++17','-march=native','-pthread',name,'-o',tag],
                       cwd=d,check=True)
    def run(log,*args):
        with (d/(log+'.log')).open('x') as f:
            subprocess.run(args,cwd=d,stdout=f,check=True)
    for tag in ['host','oracle','select']:
        compile_one(tag)
    for tag,src in [('generate','free_paths'),('probe','fold_probe'),('lookup','strip')]:
        subprocess.run(['c++','-O3','-std=c++17','-march=native','-pthread',
                        'family_wave_'+src+'.cpp','-o',tag],cwd=d,check=True)
    run('choice','./select')
    ids=[x.split()[0] for x in (d/'cases').read_text().splitlines()]
    require((d/'cases').read_bytes()==(TESTS/'cases').read_bytes(),'selection')
    run('generated','./generate','model','control','g',*ids[2:])
    run('probe','./probe','model','physical','candidates')
    run('lookup','./lookup','model','physical','candidates','book')
    args=['model','physical','candidates','book']
    run('verify','./host',*args,'init',*['g'+k+'.right' for k in ids])
    run('oracle','./oracle',*args,*ids)
    package(d)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('destination',type=Path)
    reproduce(ap.parse_args().destination.resolve())
