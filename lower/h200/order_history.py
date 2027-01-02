"""Local, optional cross-batch scheduling hints. No proof or coverage inputs.

One immutable record per audited family, irrespective of how many times
the snapshot is copied. A new policy needs a new history version.
"""
from collections import defaultdict,deque
from functools import lru_cache
import gzip
from pathlib import Path
import re

from adaptive_order import WINDOW,features
from model import ROOT,require
from run import HERE,encode,read,sha,write

VERSION='order-v1'
CACHE=ROOT/'data/target-history'/VERSION
MAX_WORK=WINDOW*max(features(i)[1] for i in range(16))


@lru_cache(None)
def orders():
    with gzip.open(HERE/'results/pilot24/catalogue.gz','rt') as f:
        return {i:int(s.split()[1]) for i,s in enumerate(f,31)}


def check(i,rows):
    require(i in orders() and isinstance(rows,list) and len(rows)<=1024,'family history')
    last=-1
    for offset,a,b in rows:
        require(all(type(x)==int for x in (offset,a,b)) and last<offset<43008
                and offset%WINDOW==0 and 0<a<=MAX_WORK and 0<b<=MAX_WORK,
                'invalid window')
        last=offset


def record(i,rows,cache=CACHE):
    check(i,rows)
    if not rows: return False
    cache.mkdir(parents=True,exist_ok=True)
    path=cache/f'{i}.json'
    if path.exists(): return False
    try:
        write(path,dict(version=VERSION,family=i,rows=rows))
    except FileExistsError:
        return False
    return True


def remember(snapshot,jobs,cache=CACHE):
    log=snapshot/'search.log'
    audit=snapshot/'audit.log'
    if not log.is_file() or not audit.is_file(): return 0
    verified={int(i) for i in re.findall(
        r'^audited (\d+) verified 11520 distinct positions,',audit.read_text(),re.M)}
    eligible={i for i in verified.intersection(jobs) if not (cache/f'{i}.json').exists()}
    if not eligible: return 0
    rows=defaultdict(list)
    supplied=[]
    for line in log.read_text().splitlines():
        fields=line.split()
        if len(fields)==6 and fields[0]=='ordering' and fields[3] in ('baseline','adaptive'):
            i,offset,a,b=map(int,(fields[1],fields[2],fields[4],fields[5]))
            if i in eligible and a and b:
                rows[i].append([offset,a,b])
        if len(fields)==5 and fields[0]=='supplied' and fields[2]=='23':
            i=int(fields[1])
            if i in eligible and all(v[0]+WINDOW<=int(fields[3]) for v in rows[i]):
                supplied.append(i)
    return sum(record(i,rows[i],cache) for i in supplied)


def pack(exclude,cache=CACHE):
    # Check every local checksum. Ignore a damaged hint, never a receipt.
    recent=defaultdict(lambda:deque(maxlen=32))
    for path in sorted(cache.glob('*.json'),key=lambda p:(p.stat().st_mtime_ns,p.name)):
        try:
            i=int(path.stem)
            if i in exclude or path.name!=f'{i}.json': continue
            obj=read(path)
            require(obj['version']==VERSION and obj['family']==i,'stale history')
            check(i,obj['rows'])
            for offset,a,b in obj['rows']:
                key=orders()[i],offset==0
                recent[key].append([i,offset,key[0],a,b])
        except (ValueError,KeyError,TypeError,OSError):
            continue
    rows=[row for key in sorted(recent) for row in recent[key]]
    if not rows: return {}
    obj={'version':VERSION,'rows':rows}
    return {'data/pilot/ordering.json':encode(dict(body=obj,sha256=sha(encode(obj))))}
