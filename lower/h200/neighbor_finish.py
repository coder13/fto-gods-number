"""Try a local positive-only CPU helper on a nearly covered neighbour.

The helper is optional and time-limited. A timeout leaves the body
unclassified. Only a complete, independently replayed ledger is written.
"""
import argparse
import ast
import gzip
from pathlib import Path
import re
import subprocess

from audit_rows import extra_rows, native_end
from cpu_assist import position
from ledger import verify
from model import ROOT, frames, moves, play, solved, step
from neighbor_certificate import collect, rename_moves
from neighbor_seeds import ACTIONS, canonical
from run import fmt, parse
from target_ledger import catalogue_bases


def base_for(source, move, target):
    word=parse(catalogue_bases()[source])+[move]
    raw=play(solved,word)[24:]
    key,g=canonical(raw)
    if key!=target:
        raise ValueError('wrong target')
    p,c=ACTIONS[g]
    frame=step(c,step(solved,p))
    index=frames.index(frame)
    text=(ROOT/'lean/Fto/Frames.lean').read_text()
    paths={0:[]}
    for i,w in re.findall(r'\| (\d+) => (\[[^\]]*\])',text):
        paths[int(i)]=ast.literal_eval(w)
    rename=rename_moves(g)
    base=paths[index]+[rename[m] for m in word]
    if play(solved,base)[24:]!=target:
        raise ValueError('base reconstruction')
    return fmt(base)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=int)
    p.add_argument('move',type=int,choices=range(16))
    p.add_argument('helper',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--milliseconds',type=int,default=30000)
    p.add_argument('--threads',type=int,default=2)
    p.add_argument('--max-missing',type=int,default=8)
    a=p.parse_args()
    if min(a.milliseconds,a.threads,a.max_missing)<1 or a.output.exists():
        p.error('positive limits and a new output path required')
    target,corners,words=collect(a.source,a.move)
    missing=[i for i in range(len(corners)) if i not in words]
    print('missing',len(missing),'of',len(corners),flush=True)
    if len(missing)>a.max_missing:
        raise ValueError('too many missing rows')
    if missing:
        base=base_for(a.source,a.move,target)
        raws=[position(base,corners[i].hex()) for i in missing]
        proc=subprocess.run([str(a.helper.resolve()),'--in-memory',str(a.threads),
                             str(a.milliseconds)],input='\n'.join(raws)+'\n',
                            text=True,capture_output=True,check=True,
                            timeout=180+len(raws)*a.milliseconds/1000)
        lines=proc.stdout.splitlines()
        if len(lines)!=len(raws)+1 or lines[0]!='ready':
            raise ValueError('helper protocol')
        for i,raw,line in zip(missing,raws,lines[1:],strict=True):
            observed,word=line.split('\t')
            if observed!=raw:
                raise ValueError('helper response mismatch')
            if not word:
                print('unresolved row',i,flush=True)
                continue
            candidates=dict(extra_rows([raw+'\t'+word],target))
            w=candidates.get(corners[i].hex())
            if w is None or len(w)>23 or native_end(corners[i]+target,w) not in frames:
                raise ValueError('invalid helper word')
            words[i]=w
    if len(words)!=len(corners):
        print('partial result, no certificate written',flush=True)
        return
    data=gzip.compress(('FTO1 '+target.hex()+'\n'+
                        ''.join(fmt(words[i])+'\n' for i in range(len(corners)))).encode(),mtime=0)
    record=verify(-1,data)
    with a.output.open('xb') as f: f.write(data)
    print('verified',record,flush=True)


if __name__=='__main__':
    main()
