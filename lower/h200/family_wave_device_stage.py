"""Build the fixed two-panel benchmark without packing any account files."""
from hashlib import sha256
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import tarfile

from family_wave_strip import BUCKETS, HERE, SAVED, FREE, FOLD, records, build, projection, require
from family_wave_free import panel, encode

SOURCES="""family_wave_device.cpp family_wave_strip_scan.cpp family_wave_fold_land.cpp
family_wave_offsets.cpp family_wave_dual_probe.cpp family_wave_dual.cpp
family_wave_fan.cpp family_wave_slice.cpp family_wave_colour_audit.cpp
family_wave_check.cpp family_wave_fold.cpp family_wave_device.hpp
family_wave_free_paths.cpp family_wave_many.cpp six_lifted_shell.cpp
six_mixed_probe.cpp twist_packed.cpp twist_transform.hpp
six_mixed_cycle.hpp six_incidence_counts.hpp family_wave_device_ties.hpp
family_wave_strip.cpp family_wave_fold_probe.cpp family_wave_device.cu

family_wave_device_bench.py""".split()


def stage(d):
    build(d)
    (d/'physical').write_bytes(projection())
    (d/'control').write_bytes(encode(panel()[:1]))
    for name in SOURCES:
        src=(HERE/name).read_text()
        if name=='six_lifted_shell.cpp':
            line='sort(tmp.begin(),tmp.end(),lessKey);'
            require(src.count(line)==1,'generator')
            src=src.replace(line,line+'\n#include "family_wave_device_ties.hpp"')
        (d/name).write_text(src)
    subprocess.run(['c++','-O3','-std=c++17','-pthread','-march=native','-DWAVE_CAPTURE_TIES',
                    'family_wave_free_paths.cpp','-o','capture'],cwd=d,check=True)
    with (d/'capture.log').open('x') as log:
        subprocess.run(['./capture','model','control','g',*map(str,BUCKETS)],cwd=d,stdout=log,check=True)
    return package(d)


def package(d):
    expected={'book':'5ca484f3d96ecc622e49d1f0a7fb916573c50921ba594a8fba94941e5bb7623e','lanes':[]}
    hashes=json.loads((FREE/'result.json').read_text())['factors']
    for j,b in enumerate(BUCKETS):
        file=f'g{b}.right'
        expected[file]=hashes[file]
        require(sha256((d/file).read_bytes()).hexdigest()==hashes[file],'factors')
        body=gzip.decompress((SAVED/f'hits{j}.gz').read_bytes())
        expected[file+'.packed.hits.txt']=sha256(body).hexdigest()
    prior=[x for x in records(FOLD,'run','lane') if x['stage']==2]
    scans=[x for x in records(SAVED,'scan','lane') if not x['control']]
    for x,y in zip(prior,scans):
        expected['lanes'].append('lane {lane} blocks {blocks} old {old} gaps {gaps} '.format(**y)
            +f"digest {x['digest']} new {y['new']} repaired {y['repaired']} checksum {y['digest']}")
    require(len(expected['lanes'])==16,'counts')
    (d/'expected.json').write_text(json.dumps(expected,indent=2))
    # A fresh allow-list. No output directory traversal or helper credentials.
    with tarfile.open(d/'payload.tar.xz','w:xz',format=tarfile.GNU_FORMAT) as archive:
        for name in SOURCES+['expected.json','model','physical','control','ties.bin']:
            src=d/name
            require(src.is_file() and not src.is_symlink(),'input')
            archive.add(src,arcname=name,recursive=False)
    p=d/'payload.tar.xz'
    print(p.stat().st_size,sha256(p.read_bytes()).hexdigest())
    return expected


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('destination',type=Path)
    stage(ap.parse_args().destination.resolve())
