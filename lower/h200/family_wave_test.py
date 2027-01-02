"""Tiny exhaustive regressions, including seams, orientation and corrupt data."""
import argparse
from collections import Counter
import io
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from family_wave import inputs, replay, scan
from family_wave_join import key, measure, projection
from model import allow, frames, moves, play, require, solved, step, tables, undo
from run import fmt,parse


def direct(d,side,wanted):
    # No suffix compression and no edge normalization. Start in every frame.
    # Compare the full set of paths, with multiplicities and ending frame.
    expected=Counter()
    def visit(x,f,w):
        if x[24:36]==wanted[24:36] and key(x,side)[:24]==key(wanted,side)[:24]:
            if all(allow[16*i+j] for i,j in zip(w,w[1:])):
                expected[str(f),fmt(w)]+=1
        if len(w)<d:
            for m,p in enumerate(moves):visit(step(x,p),f,[m^8]+w)
    for f,g in enumerate(frames):visit(g,f,[])
    return expected


def rejects(fn):
    try:fn()
    except (ValueError,subprocess.CalledProcessError):return
    raise AssertionError('accepted corrupt stream')


def test(folder,root):
    (root/'model').write_bytes(tables())
    (root/'check').write_bytes(projection())
    cases=0
    for side in (0,1):
        for s,d in [('-',3),('01',3),('013',4)]:
            x=play(solved,parse(s))
            expect=direct(d,side,x)
            require(expect,'empty control')
            for r in range(d+1):
                raw=root/'raw'
                res=measure(root,folder/'join',folder/'checker',[s],d,r,side,export=True)
                answers=(root/'answers').read_text().splitlines()
                starts={play(frames[int(f)],undo(parse(w))) for f,w in expect}
                require({bytes.fromhex(t.split()[0]) for t in answers}==starts and
                        len(answers)==len(starts),'export disagrees')
                for line in answers:
                    x,u=line.split()
                    require(play(bytes.fromhex(x),parse(u)) in frames,'wrong solution')
                lines=raw.read_text().splitlines()
                actual=Counter(tuple(t.split()[1:]) for t in lines if t.startswith('hit '))
                require(actual==expect and res['raw_hits']==sum(expect.values()),'join vs direct')
                if r==d:
                    raw.write_text('\n'.join(lines[:-1])+'\n')
                    rejects(lambda:measure(root,folder/'join',folder/'checker',[s],d,r,side,raw))
                raw.unlink()
                cases+=1
    bodies=[play(solved,parse(s))[24:] for s in ['-','01','013']]
    plan=dict(depth=4,radius=1,split=2,shards=13,start=0,end=13)
    os.environ['FTO_WAVE_THREADS']='2'
    log=root/'team'
    result=scan(log,folder/'wave',bodies,plan,[1,2,3],7,False)
    require(result['hits']>0,'empty wave')
    data=log.read_text().splitlines(keepends=True)
    meta=json.loads(data[0])
    rejects(lambda:replay(iter(data[1:-1]),meta))
    rejects(lambda:replay(iter(data[1:]+['extra\n']),meta))
    text=''.join(data[1:])
    for wrong in [text.replace('hit 0 ','hit 1 ',1),text.replace('group 0 0 1','group 1 0 1',1)]:
        require(wrong!=text,'mutation failed')
        rejects(lambda:replay(io.StringIO(wrong),meta))
    rejects(lambda:inputs([bodies[0]]*2,plan,[1],7))
    # Every shard range must be independently replayable, including
    # partial batches and omitted shorter-than-split solutions.
    a=scan(root/'part1',folder/'wave',bodies,dict(plan,end=5),[2],7,False)
    b=scan(root/'part2',folder/'wave',bodies,dict(plan,start=5),[2],7,False)
    require(a['hits']+b['hits']==result['hits'],'shard boundary')
    print('passed',cases,'exhaustive joins, CPU team and receipt checks')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    args=p.parse_args()
    with TemporaryDirectory(dir=args.directory) as tmp:test(args.directory.resolve(),Path(tmp))
