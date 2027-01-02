"""Compact, replayable ledger of fully solved noncorner families.

Records positive evidence only. The GPU log, its search order and the
receipt files are unnecessary for checking these explicit solutions.
"""
import argparse,gzip,hashlib,os
from collections import Counter
from pathlib import Path
from multiprocessing import Pool
from audit_rows import corners,native_end,physical_maps,physical_play
from axis import catalog
from model import play,step,frames,moves,solved,group_actions,identity,require,undo
from run import parse,fmt
from positive import convert,stickers32

def fingerprint(body):
    return hashlib.sha256(min(step(c,step(solved[:24]+body,p))[24:]
                              for p,c in group_actions())).hexdigest()

def transport(x,body):
    for p,c in group_actions():
        if step(c,step(x,p))[24:]==body:
            inv=bytes(p.index(i) for i in identity)
            return p,c,[moves.index(step(inv,step(m,p))) for m in moves]
    raise ValueError('unrelated family')

def collect(i,base,paths):
    body=play(solved,parse(base))[24:]
    rows={}
    for path in paths:
        source=None
        for line in path.read_text().splitlines():
            key,raw,word=line.split('\t')
            x=convert.project(list(map(int,raw)))
            if source is None:
                source=x[24:]
                p,c,rename=transport(x,body)
            require(x[:24].hex()==key and x[24:]==source,'input position')
            corner=step(c,step(x,p))[:24]
            w=[rename[convert.move(m)] for m in word.split()]
            require(len(w)<=23,'input budget')
            if corner not in rows or len(w)<len(rows[corner]):
                rows[corner]=w
    if len(rows)<11520:
        print('partial',i,len(rows),flush=True)
        return None
    require(set(rows)==corners(),'universe')
    # Order is lexicographic on the native 24-byte corner row.
    return gzip.compress(('FTO1 '+body.hex()+'\n'+''.join(fmt(rows[k])+'\n'
                          for k in sorted(rows))).encode(),mtime=0)

def verify(i,data):
    lines=gzip.decompress(data).decode().splitlines()
    version,raw=lines[0].split()
    body=bytes.fromhex(raw)
    require(version=='FTO1' and len(body)==36 and len(lines)==11521,'format')
    goals={convert.project(y):y for r in stickers32.frames()
           for y in [step(stickers32.SOLVED,r)]}
    geo=physical_maps()
    universe=sorted(corners())
    require(len(universe)==11520 and set(goals)==set(frames),'model')
    hist=Counter()
    for corner,line in zip(universe,lines[1:],strict=True):
        w=parse(line)
        x=corner+body
        y=native_end(x,w)
        require(len(w)<=23 and y in goals,'solution')
        raw=physical_play(goals[y],undo(w),geo)
        require(convert.project(raw)==x,'physical start')
        require(physical_play(raw,w,geo)==goals[y],'physical end')
        hist[len(w)]+=1
    return (i,fingerprint(body),body.hex(),sum(hist.values()),max(hist),
            hist[23],hashlib.sha256(data).hexdigest())

def task(job):
    i,dest,base,paths=job
    path=dest/f'{i}.txt.gz'
    if paths:
        data=collect(i,base,paths)
        if data is None: return None
    else:
        data=path.read_bytes()
    row=verify(i,data)
    if paths:
        tmp=path.with_suffix('.tmp')
        tmp.write_bytes(data)
        os.replace(tmp,path)
    print('verified',i,row[3:6],flush=True)
    return row

def main(a):
    dest=a.dest
    require(__debug__,'enable assertions')
    if a.runs:
        dest.mkdir(exist_ok=True,parents=True)
        bases=[x[0] for x in catalog()]
        if a.extra: bases.extend(s.split()[2] for s in a.extra.read_text().splitlines())
        files={}
        for d in a.runs:
            for p in d.glob('*.tsv'):
                k=p.name.split('.')[0].removeprefix('axis')
                if k.isdigit(): files.setdefault(int(k),[]).append(p)
        jobs=[(i,dest,bases[i],paths) for i,paths in files.items()]
    else:
        jobs=[(int(p.name.split('.')[0]),dest,None,[]) for p in dest.glob('*.txt.gz')]
    with Pool(a.workers) as pool:
        records=sorted(row for row in pool.imap_unordered(task,jobs) if row)
    require(records and len({r[1] for r in records})==len(records),'empty or duplicate families')
    index='family\torbit_sha256\tnative_body_hex\tpositions\tmax_witness\twitnesses_23\tfile_sha256\n'
    index+=''.join('\t'.join(map(str,row))+'\n' for row in records)
    manifest=dest/'index.tsv'
    if a.runs:
        require({int(p.name.split('.')[0]) for p in dest.glob('*.txt.gz')}=={r[0] for r in records},'stale files')
        tmp=manifest.with_suffix('.tmp')
        tmp.write_text(index)
        os.replace(tmp,manifest)
    else: require(index==manifest.read_text(),'manifest mismatch')
    print(len(records),'families',sum(r[3] for r in records),'positions',sum(r[5] for r in records),'23-turn words')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--runs',type=Path,nargs='+')
    ap.add_argument('--extra',type=Path)
    ap.add_argument('--workers',type=int,default=4)
    main(ap.parse_args())
