"""Build a resumable A40 target-search archive from pilot and search receipts."""
import argparse
import base64
import gzip
import hashlib
import io
import json
import lzma
from pathlib import Path
import re
import sys
import tarfile

from trial_payload import HERE, proposal

ENGINE_SHA='6325dcdd9eb8e4f87e4ee51e70b4a86c15a6228e5603d9b16f63d0920ee4c931'
RESULTS=HERE/'results/runpod-a40'
SEED_NAME=re.compile(r'axis([0-9]+)\.(22|23)/(plan|[0-9]{7})\.json')


def build(jobs,seeds,snapshot,output,ahead=None,*,use_queue=True):
    if not jobs or len(set(jobs))!=len(jobs) or min(jobs)<31:
        raise ValueError('invalid jobs')
    # This is a scheduling warning only. Explicit replay and benchmark
    # jobs remain possible. Never drop an ID based on an index line.
    known=set()
    for table in (RESULTS/'completed.tsv',HERE/'results/ledger/index.tsv'):
        if table.is_file():
            known.update(int(token) for line in table.read_text().splitlines()
                         if (token:=line.partition('\t')[0]).isdigit())
    overlap=sorted(known.intersection(jobs))
    if overlap:
        print('Already listed as complete',overlap,
              'Use remaining_targets.py before staging to check and omit these jobs.',
              file=sys.stderr,flush=True)
    argv=proposal('A40',0.59)
    _,source=json.loads(lzma.decompress(base64.b64decode(''.join(argv[6:]))))
    for name in ('fleet.py','pilot_rows.py','audit_rows.py','union_check.py',
                 'target_audit.py','cpu_assist.py','target_stream.py','adaptive_order.py','runpod_resume_target.sh'):
        source['lower/h200/'+name]=(HERE/name).read_text()
    with gzip.open(HERE/'results/pilot24/catalogue.gz','rt') as f:
        source['catalogue']=f.read()
    source['families.txt']=' '.join(map(str,jobs))+'\n'
    files={name:body.encode() for name,body in source.items()}
    engine=gzip.decompress((RESULTS/'engine-a40-6325dcdd9eb8.gz').read_bytes())
    if hashlib.sha256(engine).hexdigest()!=ENGINE_SHA:
        raise ValueError('engine digest')
    files['data/bin/engine']=engine
    import next_cpu
    cpu=next_cpu.pending() if use_queue else None
    if cpu:
        token,raw=cpu
        files['data/bin/target-cpu']=raw
        print('CPU helper included',hashlib.sha256(raw).hexdigest(),flush=True)
    selected=set(jobs)
    # Keep the physical words separate from worker receipts. No change to
    # the engine fingerprint, plan or required set of four-turn openings.
    from positive_bank import select
    files.update(select(selected))
    from order_history import pack
    files.update(pack(selected))
    for archive in seeds:
        with tarfile.open(archive) as t:
            for m in t:
                if m.isdir():
                    continue
                match=SEED_NAME.fullmatch(m.name)
                if not m.isfile() or not match:
                    raise ValueError('unexpected seed member')
                if int(match[1]) in selected:
                    files['data/pilot/'+m.name]=t.extractfile(m).read()
    if snapshot:
        for folder in (snapshot/'data/search').glob('axis*'):
            match=re.fullmatch(r'axis([0-9]+)\.(22|23)',folder.name)
            if not match or int(match[1]) not in selected:
                continue
            for p in folder.glob('*.json'):
                rel=str(p.relative_to(snapshot/'data/search'))
                if not SEED_NAME.fullmatch(rel) and not (
                        match[2]=='23' and p.name in ('ahead.json','assist.json')):
                    raise ValueError('unexpected checkpoint member')
                files['data/search/'+rel]=p.read_bytes()
    if ahead:
        from cpu_assist import unpack
        from target_ledger import catalogue_bases
        from run import encode,read,sha
        for i in jobs:
            rel=f'axis{i}.23/ahead.json'
            path=ahead/rel
            if not path.is_file(): continue
            if path.is_symlink(): raise ValueError('linked CPU file')
            obj=read(path)
            list(unpack(obj,i,catalogue_bases()[i]))
            key='data/search/'+rel
            data=encode(dict(body=obj,sha256=sha(encode(obj))))
            if key in files and files[key]!=data:
                raise ValueError('conflicting ahead solutions')
            files[key]=data
    with tarfile.open(output,'x:gz',format=tarfile.USTAR_FORMAT) as t:
        for name,data in sorted(files.items()):
            info=tarfile.TarInfo(name)
            info.size=len(data)
            info.mode=0o700 if name in ('data/bin/engine','data/bin/target-cpu') else 0o600
            t.addfile(info,io.BytesIO(data))
    digest=hashlib.sha256(output.read_bytes()).hexdigest()
    if cpu: next_cpu.staged(token,digest)
    print(output,'bytes',output.stat().st_size,'sha256',digest)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--jobs',type=Path,required=True,help='JSON array')
    ap.add_argument('--seeds',type=Path,nargs='+',required=True)
    ap.add_argument('--snapshot',type=Path)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--ahead',type=Path,help='verified prepare_cpu.py output')
    ap.add_argument('--gpu-only',action='store_true',help='leave the queued helper for another batch')
    a=ap.parse_args()
    build(json.loads(a.jobs.read_text()),a.seeds,a.snapshot,a.output,a.ahead,use_queue=not a.gpu_only)
