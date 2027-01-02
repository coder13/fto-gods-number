"""Spend a fixed time testing a transitive body. Run under an OS timeout."""
import argparse
import json
from pathlib import Path
from time import monotonic

from model import close_corners, play, require, solved
from run import (check_receipt, parse, read, receipt, summarize, validate, worker)


def schedule(n):
    # Sample across all six second moves before draining the queue.
    pilot = min(24, n)
    chosen = [(2*i+1)*n//(2*pilot) for i in range(pilot)]
    # With 1,536 shards the midpoints are all even. That samples only
    # the ten-prefix jobs and misses every eleven-prefix job.
    if n == 1536:
        chosen = [v + (i % 2) for i,v in enumerate(chosen)]
    return chosen + sorted(set(range(n)) - set(chosen))


def report(directory,plan,root,indices):
    from model import corner_tree, witness
    from run import sha, encode
    covered=set()
    for i in indices:
        covered.update(check_receipt(plan,i,read(receipt(directory,i)),root))
    closed=close_corners(plan['base'],covered)
    missing=sorted(c for c in corner_tree() if c.hex() not in closed)
    result=dict(status='audited_prefix_search',plan=sha(encode(plan)),
                through=plan['depth'],required=len(indices),missing=len(missing))
    if missing:
        c=missing[0]
        w=witness(parse(plan['base']),c)
        require(play(solved,w)==c+root[24:] and len(w)>plan['depth'],'bad witness')
        result.update(uncovered_corner=c.hex(),witness=w,state=play(solved,w).hex())
    print(json.dumps(result))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dir',type=Path)
    ap.add_argument('--engine',type=Path,required=True)
    ap.add_argument('--seconds',type=int,default=12600)
    ap.add_argument('--canonical',action='store_true',
                    help='audit and retain only required four-turn shards')
    ap.add_argument('--local-compact',action='store_true',
                    help='allow a longer run on an unmetered radius-ten machine')
    ap.add_argument('--prior',type=Path,nargs='+',default=[],
                    help='use replayed positive receipts only for early stopping')
    args = ap.parse_args()
    args.replay = False
    start = monotonic()
    plan = read(args.dir/'plan.json')
    validate(plan)
    if args.local_compact:
        require(plan['radius']==10 and plan['depth']==23 and args.canonical,'local plan')
    require(plan['pair'] and 0 < args.seconds <= (57600 if args.local_compact else 12600),
            'pair mode and time limit required')
    root = play(solved,parse(plan['base']))
    pending, covered = [], set()
    indices = list(range(plan['shards']))
    if args.canonical:
        from prefix23 import checked
        from run import prefix_count
        require(plan['split']==4 and plan['shards']==prefix_count(plan),'one shard per prefix')
        indices = checked(plan['base'],4)
        print('audited prefix shards',len(indices),'of',plan['shards'],flush=True)
    for j in schedule(len(indices)):
        i = indices[j]
        path = receipt(args.dir,i)
        if path.exists():
            covered.update(check_receipt(plan,i,read(path),root))
        else:
            pending.append(i)
    # Never use prior work to skip a required shard or certify absence.
    for directory in args.prior:
        old = read(directory/'plan.json')
        require(old['base']==plan['base'] and old['depth']<=plan['depth'],'incompatible prior')
        for i in range(old['shards']):
            path=receipt(directory,i)
            if path.exists():
                covered.update(check_receipt(old,i,read(path),root))
    closed = close_corners(plan['base'], covered)
    if len(closed)==11520 and pending:
        print('All rows have witnesses. No exclusion.')
        return
    times = []
    def progress(i,rec):
        closed.update(close_corners(plan['base'],set(rec['hits']) - closed))
        now = monotonic()-start
        times.append(now)
        left = len(pending)-len(times)
        if not left:
            return True
        if len(closed)==11520:
            print('All rows have witnesses. Stopping without an exclusion.')
            return False
        if now >= args.seconds:
            print('Time limit reached. Incomplete search.')
            return False
        k = len(times)
        if k == min(24,len(pending)) or k%48 == 0:
            # First elapsed includes the fixed reverse build. Count the
            # first shard in spent time but omit it from the rate estimate.
            mean = (now-times[0])/(k-1)
            estimate = now+1.25*mean*left
            print(json.dumps(dict(completed=k,remaining=left,covered=len(closed),
                  seconds_per_shard=mean,projected_seconds_with_reserve=estimate)),flush=True)
            if estimate > args.seconds:
                print('Projection exceeds budget. Incomplete search.')
                return False
        return True

    worker(args,plan,root,pending,progress)
    if len(times)!=len(pending):
        if len(closed)!=11520:
            raise SystemExit(2)
        return
    if args.prior:
        fresh=set()
        for i in indices:
            fresh.update(check_receipt(plan,i,read(receipt(args.dir,i)),root))
        require(closed==close_corners(plan['base'],fresh),'lost prior positives')
    if args.canonical:
        report(args.dir,plan,root,indices)
    else:
        summarize(args,plan,root)


if __name__ == '__main__':
    main()
