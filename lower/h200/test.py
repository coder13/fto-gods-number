"""Differential tests against unrestricted 16-way native sticker traversal."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
from run import HERE, ROOT, fmt, receipt, read, write
from model import frames, moves, undo, solved, step, play, require, corner_tree, witness, close_corners


def brute(w, d):
    found = set()
    goals = {f[24:]:f for f in frames}

    def dfs(s, path):
        if s[24:] in goals:
            found.add(play(goals[s[24:]],undo(path))[:24].hex())
        if len(path)<d:
            for i,m in enumerate(moves):
                dfs(step(s,m),path+[i])
    dfs(play(solved,w),[])
    return found


def main(engine, fast=False):
    def call(action, *opts, fail=False):
        cmd = [sys.executable,'-B',str(HERE/'run.py'),action,str(dest)]
        if action != 'collect':
            cmd += ['--engine',engine]
        p = subprocess.run(cmd+list(map(str,opts)),capture_output=True,text=True)
        require((p.returncode != 0) == fail, (cmd,p.stdout,p.stderr))
        return p.stdout

    row = re.search(r'\| 7 => (\[.*?\])',(ROOT/'lean/Fto/Frames.lean').read_text())
    frame = json.loads(row.group(1))
    require(play(solved,frame)==frames[7],'test frame')
    corners = sorted(corner_tree())
    for c in corners[::1234]:
        witness([1,2,3],c)
    cases = [([0,2,1],4,2,1,3), (frame+[12,10,2],3,3,0,1),
             ([],2,0,2,5), ([8,6,13,12],3,1,2,2), ([],0,0,0,1), ([],4,2,2,3), ([0],4,1,2,4)]
    cases.append(([],4,2,3,5))
    if fast:
        cases = cases[:1]
    with tempfile.TemporaryDirectory(dir=ROOT/'data') as tmp:
        for j,(w,d,r,k,n) in enumerate(cases):
            dest = Path(tmp)/str(j)
            call('init','--base',fmt(w),'--depth',d,'--radius',r,'--split',k,
                 '--shards',n,'--batch',7,*(['--fast'] if fast else []),
                 *(['--orbit'] if j>=5 else []), *(['--pair'] if j==7 else []))
            if not j and not fast:
                call('work','--start',1,'--stride',2)
                call('collect',fail=True)
            call('work')
            require(call('work') == '', 'completed work not skipped')
            if not fast:
                call('work','--replay')
            report = json.loads(call('collect'))
            expected = brute(w,d)
            got = set().union(*(read(receipt(dest,i))['hits'] for i in range(n)))
            if j>=5:
                got=close_corners(fmt(w),got)
            require(got == expected and len(got)==report['covered'], 'unrestricted differential')
            require(play(solved,report['witness']).hex()==report['state']
                    and report['uncovered_corner'] not in got,'witness replay')
            if not j:
                path = receipt(dest,0)
                original = path.read_bytes()
                path.write_bytes(original[:-1])
                call('collect',fail=True)
                call('work',fail=True)
                path.write_bytes(receipt(dest,1).read_bytes())
                call('collect',fail=True)
                path.write_bytes(original)
                body = read(path)
                body['expanded'][0] += 1
                path.unlink()
                write(path,body)
                call('collect',fail=True)
            print(f'case {j}: through {d}, radius {r}, {len(got)} covered, OK')
    print('unrestricted sticker comparisons, corner witnesses and receipt checks passed')


if __name__ == '__main__':
    main(sys.argv[1], '--fast' in sys.argv[2:])
