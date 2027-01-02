"""Reproduce 576-way positive FTO searches and audit shared 10+13 matches."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import permutations,product
import json
from pathlib import Path
from statistics import median
import subprocess
from time import perf_counter

from family_wave_join import projection
from family_wave_many import (A,HERE,SAVED,build,certify,encode,execute,panels,
                              receipt,recover,reverse_of)
from model import require
from neighbor_seeds import transform_body
from twist_packed import ALPHABETS

OUT=HERE/'results/family-wave/colour'
LABELS=bytes(sum(ALPHABETS,()))
NAMES=[bytes.maketrans(LABELS,bytes(u+v)) for u,v in product(*map(permutations,ALPHABETS))]
BUCKETS=[248862,99549]


def variants(b):
    return [b.translate(t) for t in NAMES]


def orbits(panel):
    # All inputs are canonical before renaming. Edges precede centres,
    # so only symmetries that fix a template's edge can identify variants.
    keys=set()
    stabilizers=Counter()
    for b in panel:
        images=[transform_body(b,g) for g in range(len(A))]
        require(min(images)==b,'noncanonical panel')
        fix=[g for g,x in enumerate(images) if x[:12]==b[:12]]
        stabilizers[len(fix)]+=1
        for x in variants(b):
            if len(fix)==1:
                keys.add(x)
            else:
                group=[transform_body(x,g) for g in fix]
                require(len(set(group))==len(group),'nontrivial stabilizer')
                keys.add(min(group))
    require(len(keys)==len(panel)*576,'overlapping families')
    return dict(distinct=len(keys),edge_stabilizers=dict(stabilizers))


def control(raw):
    rows=recover(variants(panels()['far'][0]),raw,10,13)
    back=reverse_of([rows])
    return dict(forward=len(rows),reverse=len(back),sha256=sha256(raw).hexdigest(),
                lean=certify(rows,back))


def stats(col):
    missing=[11520-k for k in col]
    return dict(hits=sum(col),touched=sum(k>0 for k in col),closed=missing.count(0),
                remaining=sum(missing),minimum_missing=min(missing),median_missing=median(missing),
                maximum_missing=max(missing))


def digest(path):
    h=sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):
            h.update(chunk)
    return h.hexdigest()


def metrics(d,name):
    rows=(d/(name+'.log')).read_text().splitlines()
    def fields(line):
        parts=line.split()
        return {k:float(v) if k in ('elapsed','setup','build','ball_end','prepare','join','right_build')
                else int(v) for k,v in zip(parts[::2],parts[1::2])}
    result=fields(rows[-1])
    for row in rows[:-1]:
        if row.startswith(('setup ','ball_end ','right ')):
            result.update(fields(row))
    return result


def report(d):
    panel=panels(560)['far']
    require((d/'wide').read_bytes()==encode(panel) and
            (d/'one').read_bytes()==encode(variants(panel[0])),'panels')
    info=orbits(panel)
    info['panel_sha256']=digest(d/'wide')
    first=b''.join(sorted((d/'report.first').read_bytes().splitlines(keepends=True)))
    baseline=b''.join(sorted(receipt(d,'reference').splitlines(keepends=True)))
    require(first==baseline,'fixed colour receipts')
    info['control_sha256']=sha256(first).hexdigest()
    info['baseline']=metrics(d,'reference')
    info['single']=metrics(d,'single')
    for name in ['.counts','.first','0','1']:
        require(digest(d/('fast'+name))==digest(d/('report'+name)),'replay disagreement')
    for tag in ['audit','fast']:
        n,t0,t1,t=(d/(tag+'.log')).read_text().split()
        require(int(n)==len(panel),'audit size')
        info[tag]=list(map(float,(t0,t1,t)))
    counts=(d/'report.counts').read_bytes()
    info['counts_sha256']=sha256(counts).hexdigest()
    data=[tuple(map(int,row.split())) for row in counts.splitlines()]
    require(len(data)==info['distinct'] and all(len(r)==3 and
            0<=max(r[:2])<=r[2]<=min(11520,sum(r[:2])) for r in data),'counts')
    x,y,z=zip(*data)
    info['coverage']=[stats(c) for c in (x,y,z)]
    info['overlap']=sum(x)+sum(y)-sum(z)
    info['incremental']=sum(z)-sum(x)
    for i,(name,label) in enumerate([('full','wide'),('full2','second')]):
        home=gzip.decompress((SAVED/(label+'.gz')).read_bytes())
        require(home==(d/f'report{i}').read_bytes(),'original naming')
        result=metrics(d,name)
        repeat=metrics(d,name+'-par')
        require(result['hits']==info['coverage'][i]['hits'] and
                result['families']==info['distinct'] and
                result['home']==len(home.splitlines()),'log totals')
        for key in result.keys()-{'setup','build','elapsed'}:
            require(result[key]==repeat[key],key)
        result['sha256']=digest(d/name)
        require(result['sha256']==digest(d/(name+'-par')),'parallel receipts')
        result['parallel']=repeat
        info[str(BUCKETS[i])]=result
    with (d/'full').open('rb') as f:
        single=(d/'single').read_bytes()
        require(single==f.read(len(single)) and len(single)==4+24*len(first.splitlines()),
                'standalone panel')
    return info,counts,first


def run(d):
    t=perf_counter()
    build(d)
    panel=panels(560)['far']
    (d/'wide').write_bytes(encode(panel))
    (d/'one').write_bytes(encode(variants(panel[0])))
    (d/'physical').write_bytes(projection())
    for exe,stem,flags in [('colour','colour',[]),('check','colour_audit',[]),
                           ('scalar','colour_audit',['-DWAVE_SCALAR'])]:
        subprocess.run(['c++','-std=c++17','-march=native','-O3','-pthread',*flags,
                        HERE/f'family_wave_{stem}.cpp','-o',d/exe],check=True)
    print('preparation and compilation',perf_counter()-t,flush=True)
    execute(d,'reference','one',576,1,2,BUCKETS[0],1,576,0,10,13,'screen')
    def search(name,n,bucket,jobs):
        with (d/(name+'.log')).open('x') as log:
            subprocess.run([d/'colour','model','wide',str(n),str(bucket),name,str(jobs)],
                           stdout=subprocess.DEVNULL,stderr=log,check=True,cwd=d)
        print(name,metrics(d,name),flush=True)
    search('single',1,BUCKETS[0],1)
    for jobs,suffix in [(1,''),(4,'-par')]:
        for name,bucket in zip(['full','full2'],BUCKETS):
            search(name+suffix,560,bucket,jobs)
    for binary,prefix,label in [('scalar','report','audit'),('check','fast','fast')]:
        with (d/(label+'.log')).open('x') as log:
            subprocess.run([d/binary,'model','physical','wide','full','full2',prefix],
                           cwd=d,stdout=log,check=True)
    info,counts,raw=report(d)
    (d/'bench.json').write_text(json.dumps(info,indent=2)+'\n')
    require(counts==gzip.decompress((OUT/'counts.gz').read_bytes()),'published counts')
    require(raw==gzip.decompress((OUT/'control.gz').read_bytes()),'published solutions')
    for key in map(str,BUCKETS):
        require(info[key]['sha256']==json.loads((OUT/'bench.json').read_text())[key]['sha256'],
                'published receipts')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,help='new empty path for rebuilding the entire benchmark')
    args=parser.parse_args()
    if args.run:
        run(args.run.resolve())
    info=json.loads((OUT/'bench.json').read_text())
    raw=gzip.decompress((OUT/'control.gz').read_bytes())
    counts=gzip.decompress((OUT/'counts.gz').read_bytes())
    require(sha256(raw).hexdigest()==info['control_sha256'] and
            sha256(counts).hexdigest()==info['counts_sha256'],'digest')
    rows=list(zip(*(map(int,row.split()) for row in counts.splitlines())))
    require([stats(c) for c in rows]==info['coverage'],'coverage')
    require(control(raw)==json.loads((OUT/'control.json').read_text()),'Lean control')
    print('Verified 576-family control in Lean. Full-panel counts recomputed from saved summary.')


if __name__=='__main__':
    main()
