"""Local, restartable workers for a fixed edges/centres search."""
import argparse
from functools import lru_cache
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time
from model import (ROOT, DATA, GEN, allow, frames, moves, play, require, solved,
                   tables, undo, witness, corner_tree, stabilizer, seconds, close_corners)

HERE = Path(__file__).resolve().parent
DIGITS = "0123456789abcdef"
PLAN_KEYS = set('schema base depth radius split shards batch fast orbit pair engine sources'.split())


def encode(x):
    return (json.dumps(x, sort_keys=True, separators=(',', ':'))+'\n').encode()


def sha(b):
    return sha256(b).hexdigest()


def digest(p):
    return sha(p.read_bytes())


def sources():
    return {str(p.relative_to(ROOT)): digest(p) for p in
            (DATA, GEN, HERE/'model.py', HERE/'engine.cu', HERE/'run.py')}


def write(path, obj):
    raw = encode(dict(body=obj, sha256=sha(encode(obj))))
    with NamedTemporaryFile(dir=path.parent, delete=False) as f:
        try:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
            # Never replace earlier receipts, even if workers race.
            os.link(f.name, path)
        finally:
            os.unlink(f.name)


def read(path):
    raw = path.read_bytes()
    outer = json.loads(raw)
    obj = outer['body']
    require(raw == encode(dict(body=obj, sha256=sha(encode(obj)))), f'checksum {path}')
    return obj


@lru_cache(None)
def ways(last, rem):
    if rem == 0:
        return 1
    return sum(ways(m, rem-1) for m in range(16) if last == -1 or allow[16*last+m])


def ordinal(w):
    return _ordinal(tuple(w))


@lru_cache(65536)
def _ordinal(w):
    rank, prev = 0, -1
    for i, m in enumerate(w):
        rank += sum(ways(j, len(w)-1-i) for j in range(m)
                    if prev == -1 or allow[16*prev+j])
        prev = m
    return rank


def cumulative(k, length, extra, prev=-1):
    """Number of extensions by extra turns among first k length-prefixes."""
    if not k:
        return 0
    if k == ways(prev, length):
        return ways(prev, length+extra)
    total = 0
    for m in range(16):
        if prev != -1 and not allow[16*prev+m]:
            continue
        size = ways(m, length-1)
        total += cumulative(min(k, size), length-1, extra, m)
        k -= min(k, size)
        if not k:
            break
    return total


def parse(raw):
    require(raw == '-' or (raw and all(x in DIGITS for x in raw)), 'expected hex word or -')
    return [] if raw == '-' else [int(x, 16) for x in raw]


def fmt(w):
    return ''.join(DIGITS[m] for m in w) or '-'


def validate(p):
    require(set(p) == PLAN_KEYS and p['schema'] == 'corner-batch-3', 'unknown plan')
    parse(p['base'])
    require(type(p['orbit']) is bool and (not p['orbit'] or p['split'] >= 2),
            'orbit mode needs split >= 2')
    require(type(p['pair']) is bool and (not p['pair'] or
            (p['orbit'] and p['split'] >= 3 and seconds(p['base']))), 'bad pair plan')
    require(p['sources'] == sources(), 'model or program changed')
    d, r, k, n, b = (p[x] for x in ('depth','radius','split','shards','batch'))
    require(all(type(x) is int for x in (d,r,k,n,b)) and type(p['fast']) is bool, 'types')
    require(0 <= d <= 24 and 0 <= k <= min(6,d) and 0 <= r <= min(11,d)
            and 1 <= n <= prefix_count(p) and 1 <= b <= 2**20
            and (p['fast'] or r <= 6), 'invalid sizes')


def prefix_count(p):
    k = p['split']
    if p['pair']:
        return len(seconds(p['base']))*ways(-1,k-2)
    if p['orbit']:
        return len(stabilizer(p['base'])[1])*ways(-1,k-1)
    return ways(-1,k)


def preceding(p, count, extra):
    k = p['split']
    if p['pair']:
        full,rem = divmod(count,ways(-1,k-2))
        return full*ways(-1,k-2+extra)+cumulative(rem,k-2,extra)
    if p['orbit']:
        full,rem = divmod(count,ways(-1,k-1))
        return full*ways(-1,k-1+extra)+cumulative(rem,k-1,extra)
    return cumulative(count,k,extra)


def bounds(p, i):
    n = prefix_count(p)
    return n*i//p['shards'], n*(i+1)//p['shards'], n


# A permutation indexes the preceding row. Compose inverse moves from
# right to left, then index the goal frame once. The receipt auditor
# independently replays retained words with the ordinary move loop.
_INVERSE = tuple(moves[m ^ 8] + bytes(196) for m in range(16))
_FRAME = tuple(f + bytes(196) for f in frames)


def inverse_start(f, w):
    indices = bytes(range(60))
    for m in w:
        indices = indices.translate(_INVERSE[m])
    return indices.translate(_FRAME[f])


def hit(p, i, f, raw, root, *, fast=False):
    w = parse(raw)
    require(0 <= f < 12 and len(w) <= p['depth'], 'hit out of range')
    tail = w[2:] if p['pair'] else w[1:] if p['orbit'] else w
    require(all(allow[16*a+b] for a,b in zip(tail,tail[1:])), 'illegal normal word')
    k = p['split']
    a,b,_ = bounds(p,i)
    rank = ordinal(w[:k])
    if p['pair'] and w:
        require(w[0]==0, 'first move')
        if len(w)>1:
            rank = seconds(p['base']).index(w[1])*ways(-1,k-2) + ordinal(w[2:k])
    elif p['orbit'] and w:
        reps = stabilizer(p['base'])[1]
        rank = reps.index(w[0])*ways(-1,k-1) + ordinal(w[1:k])
    require((i == 0 if len(w)<k else a <= rank < b), 'wrong hit shard')
    x = inverse_start(f,w) if fast else play(frames[f], undo(w))
    require(x[24:] == root[24:] and x[:24] in corner_tree(), 'false hit')
    return x[:24].hex()


def check_receipt(p, i, rec, root):
    require(set(rec) == set('plan shard begin count expanded hits'.split())
            and rec['plan'] == sha(encode(p)) and rec['shard'] == i, 'wrong receipt')
    a,b,n = bounds(p,i)
    require(rec['begin'] == [a,b,n], 'wrong range')
    k = p['split']
    counts = rec['expanded']
    require(len(counts) == p['depth']-k and all(type(x) is int and x>=0 for x in counts),
            'missing levels')
    for j,x in enumerate(counts):
        if j == 0 or k+j < p['depth']-p['radius']:
            expected = preceding(p,b,j)-preceding(p,a,j)
            require(x == expected, 'incomplete unfiltered level')
        else:
            require(x <= 16*counts[j-1], 'too many nodes')
    require(type(rec['count']) is int and rec['count'] >= len(rec['hits']) and
            bool(rec['count']) == bool(rec['hits']), 'hit count')
    for c,(f,w) in rec['hits'].items():
        require(hit(p,i,f,w,root) == c, 'bad corner')
    return rec['hits']


def receipt(dir, i):
    return dir/f'{i:07d}.json'


def take(stream, tag):
    line = stream.readline()
    fields = line.split()
    require(line.endswith('\n') and fields and fields[0] == tag, f'expected {tag}')
    return fields[1:]


def execute_shard(proc,args,p,root,i,start):
    print(i,file=proc.stdin,flush=True)
    idx,*begin = map(int,take(proc.stdout,'begin'))
    require(idx==i, 'wrong header')
    hits, total = {}, 0
    while True:
        line = proc.stdout.readline()
        require(line.endswith('\n'), 'worker stopped before done')
        fields = line.split()
        if fields[0] == 'done':
            idx, n, *counts = map(int,fields[1:])
            require(idx == i and n == total, 'bad footer')
            break
        if getattr(args,'merge',False):
            tag,f,w,n,key=fields
            require(tag=='merged' and int(n)>0 and key not in hits,'bad merged hit')
        else:
            tag,f,w=fields
            n,key=1,None
            require(tag=='hit','bad worker output')
        c = hit(p,i,int(f),w,root,fast=True)
        require(key is None or key==c,'merged corner mismatch')
        # Keep deterministic shortest word per covered corner.
        rank = (0 if w == "-" else len(w)), w, int(f)
        if c not in hits or rank < hits[c]:
            hits[c] = rank
        total += int(n)
    rec = dict(plan=sha(encode(p)), shard=i, begin=begin, count=total,
               expanded=counts, hits={c:[f,w] for c,(_,w,f) in hits.items()})
    check_receipt(p,i,rec,root)
    path = receipt(args.dir,i)
    if args.replay:
        require(read(path) == rec, f'replay mismatch at {i}')
    else:
        write(path,rec)
    print(json.dumps(dict(shard=i,hits=total,corners=len(hits),
                          expanded=counts,elapsed=time.monotonic()-start)),flush=True)
    return rec


def worker(args,p,root,indices,on_shard=None):
    todo = []
    for i in indices:
        path = receipt(args.dir,i)
        if path.exists() and not args.replay:
            check_receipt(p,i,read(path),root)
        else:
            todo.append(i)
    if not todo:
        return
    engine = args.engine.resolve()
    require(args.replay or digest(engine) == p['engine'], 'wrong worker binary')
    with TemporaryDirectory(dir=args.dir) as tmp:
        cfg, pos = Path(tmp)/'model', Path(tmp)/'root'
        cfg.write_bytes(tables())
        pos.write_bytes(bytes(c-24 for c in root[24:]))
        cmd = [str(engine),str(cfg),str(pos)] + [str(p[k]) for k in
                ('depth','radius','split','shards','batch')] + [str(int(p['fast']))]
        if p['orbit']:
            cmd.append(str(sum(1<<m for m in stabilizer(p['base'])[1])))
        if p['pair']:
            cmd.append(str(sum(1<<m for m in seconds(p['base']))))
        start = time.monotonic()
        with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              text=True) as proc:
            try:
                for i in todo:
                    rec=execute_shard(proc,args,p,root,i,start)
                    if on_shard and not on_shard(i, rec):
                        break
                proc.stdin.close()
                require(not proc.stdout.read() and proc.wait() == 0,'worker failure')
            finally:
                if proc.poll() is None:
                    proc.kill()


def summarize(args,p,root):
    expected = {receipt(args.dir,i).name for i in range(p['shards'])} | {'plan.json'}
    require({x.name for x in args.dir.glob('*.json')} == expected, 'missing or extra receipts')
    covered = set()
    for i in range(p['shards']):
        covered.update(check_receipt(p,i,read(receipt(args.dir,i)),root))
    if p['orbit']:
        covered = close_corners(p['base'],covered)
    missing = sorted(c for c in corner_tree() if c.hex() not in covered)
    result = dict(status='complete_search_report', through=p['depth'], covered=len(covered),
                  missing=len(missing), plan=sha(encode(p)))
    if missing:
        base = parse(p['base'])
        c = root[:24] if root[:24].hex() not in covered else missing[0]
        w = base if c == root[:24] else witness(base,c)
        require(play(solved,w)==c+root[24:] and len(w)>p['depth'],'short known witness')
        result.update(uncovered_corner=c.hex(), witness=w, state=play(solved,w).hex())
    print(json.dumps(result))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest='action',required=True)
    for name in ('init','work','collect'):
        a = sub.add_parser(name)
        a.add_argument('dir',type=Path)
        if name != 'collect':
            a.add_argument('--engine',type=Path,required=True)
        if name == 'init':
            a.add_argument('--base',required=True,help='native lowercase hex digits, or - for solved')
            for opt in ('depth','split','shards','radius','batch'):
                a.add_argument('--'+opt,type=int,required=True)
            a.add_argument('--orbit',action='store_true',help='reduce first move under body stabilizer')
            a.add_argument('--pair',action='store_true',help='also reduce second turns, requires --orbit')
            a.add_argument('--fast',action='store_true',help='build the full edge orbit index')
        if name == 'work':
            a.add_argument('--start',type=int,default=0)
            a.add_argument('--stop',type=int)
            a.add_argument('--stride',type=int,default=1)
            a.add_argument('--replay',action='store_true')
    args = cli.parse_args()
    path = args.dir/'plan.json'
    if args.action == 'init':
        p = {k:getattr(args,k) for k in ('depth','split','shards','radius','batch','base','fast','orbit','pair')}
        p.update(schema='corner-batch-3',engine=digest(args.engine),sources=sources())
        validate(p)
        tables()
        args.dir.mkdir(parents=True,exist_ok=False)
        write(path,p)
        print(json.dumps(dict(plan=sha(encode(p)),prefixes=prefix_count(p),
                              seconds=seconds(p['base']) if p['pair'] else None,
                              first=list(stabilizer(p['base'])[1]) if p['orbit'] else list(range(16)),
                              unfiltered_leaves=preceding(p,prefix_count(p),
                                  max(0,p['depth']-p['radius']-p['split'])))))
        return
    p = read(path)
    validate(p)
    root = play(solved,parse(p['base']))
    if args.action == 'work':
        stop = args.stop if args.stop is not None else p['shards']
        require(0 <= args.start < stop <= p['shards'] and args.stride>0,'shard range')
        worker(args,p,root,range(args.start,stop,args.stride))
    else:
        summarize(args,p,root)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, IndexError, TypeError) as e:
        sys.exit(f'error: {e}')
