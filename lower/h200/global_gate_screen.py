"""Bounded screening and separate two-model replay for the checkpoint samples."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess

from coverage_probe import selected_bodies
from cpu_assist import position, checked
from extend23 import HERE, check, representative, read_bank
from global_gate import palette_graph, PULL
from model import solved, play, require, group_actions, step, witness
from neighbor_seeds import canonical
from run import parse, fmt
from symmetric import realize

R = HERE/'results'


def full_bodies():
    _,b = selected_bodies()
    b.update(bytes.fromhex(v['body']) for v in json.loads(
        (R/'neighbors-20261231/manifest.json').read_text())['certificates'])
    b.add(solved[24:])
    with gzip.open(R/'six-body33/ledger.txt.gz','rt') as f:
        b.add(bytes.fromhex(f.readline().split()[1]))
    covered = {canonical(t)[0] for t in b}
    require(len(covered)==1448,'census')
    return covered


def extensions(source, covered):
    index,dist,*_ = palette_graph()
    rows = []
    for j,line in enumerate(source.read_text().splitlines()):
        _,side,_,u,x,w = line.split('\t')
        if not j or side!='end':  # row zero already solved separately
            continue
        s = bytes.fromhex(x)
        h = sum(step(c,step(s,p))==s for p,c in group_actions())
        if h!=3 or canonical(s[24:])[0] in covered:
            continue
        require(len(u)==24 and play(solved,parse(u))==s,'bad path')
        check(s,parse(w),24)
        a,b = sorted(dist[index[k][bytes(get(s))]] for k,get in enumerate(PULL))
        rows.append((-a,-b,j,s,u))
    require(len(rows)==357,'different pending set')
    return [('ext'+str(j),s,u) for a,b,j,s,u in sorted(rows)[:40]]


def peaks(covered):
    rows = json.loads((R/'global-gate-peaks.json').read_text())['cases']
    result = []
    for v in rows:
        s = bytes.fromhex(v['state'])
        require(canonical(s[24:])[0] not in covered,'known body')
        result.append(('pair'+str(v['pair_orbit']),s,realize(s)))
    require(len(result)==len({representative(s)[0] for _,s,_ in result})==53,'peak count')
    return result


def screen(rows,binary,tables,ms,out):
    inputs = [position(u,s[:24].hex()) for _,s,u in rows]
    proc = subprocess.run([binary,tables,'2',str(ms)],input=''.join(v+'\n' for v in inputs),
                          text=True,capture_output=True,check=True)
    ready,*lines = proc.stdout.splitlines()
    require(ready=='ready','CPU startup')
    with out.open('x') as f:
        for (_,s,u),raw,line in zip(rows,inputs,lines,strict=True):
            y,word = line.split('\t')
            require(raw==y,'stale input')
            if word:
                key = s[:24].hex()
                w = checked(u,key,y,word)[key]
                check(s,w)
                print(s.hex(),fmt(w),sep='\t',file=f)


def audit(rows,path,pending):
    bank = {}
    for s,w in read_bank(path):
        require(s not in bank,'duplicate')
        check(s,w)
        bank[s] = w
    unknown = [(i,s,u) for i,s,u in rows if s not in bank]
    require(len(unknown)+len(bank)==len(rows),'foreign result')
    if pending:
        expected = ''.join(f'{i}\t{s.hex()}\t{u}\n' for i,s,u in unknown)
        require(pending.read_text()==expected,'wrong handoff')
    print(path.name, 'positive',len(bank),'unresolved',len(unknown))
    return unknown


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--extensions',type=Path,help='pending.tsv after the six-bank pass')
    p.add_argument('--handoff',type=Path,help='export legal paths for unresolved peak cases')
    p.add_argument('--cpu',type=Path)
    p.add_argument('--tables',default='--in-memory')
    p.add_argument('--ms',type=int,default=2000)
    p.add_argument('--out',type=Path)
    args = p.parse_args()
    bodies = full_bodies()
    rows = extensions(args.extensions,bodies) if args.extensions else peaks(bodies)
    if args.cpu:
        require(args.out and args.ms>0,'provide fresh output and positive time limit')
        screen(rows,args.cpu,args.tables,args.ms,args.out)
    path = args.out or R/('global-gate-bank.tsv' if args.extensions else 'global-gate-peak-bank.tsv')
    unknown = audit(rows,path,R/'global-gate-pending.tsv' if args.extensions and not args.out else None)
    if args.handoff:
        require(not args.extensions,'peak handoff only')
        targets = []
        for i,s,u in unknown:
            h = sum(step(c,step(s,p))==s for p,c in group_actions())
            path = witness(parse(u),s[:24])
            require(play(solved,path)==s,'handoff replay')
            targets.append((-h,i,s.hex(),fmt(path)))
        with args.handoff.open('x') as f:
            for _,i,x,w in sorted(targets):
                print(i,x,w,sep='\t',file=f)
    if args.extensions and not args.out:
        # Keep the original timed result reproducible, then check the later answer.
        x, = [s for i,s,_ in unknown if i=='ext1913']
        check(x,parse('140c7ac21583d8d10cbfb6b'))
        print('ext1913 independently closed after handoff')
