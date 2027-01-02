"""Independently expand a factored symmetric queue and verify both streams."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from global_checker_cells import ROOT
from model import group_actions,require

REPORT=ROOT/'global-checker-panel-index.json'


def stream(folder,packages):
    """Yield package, row, column, full symmetry order, evidence bits, state."""
    for i in range(packages):
        bases=(folder/f'{i}.bases').read_text().splitlines()
        columns=(folder/f'{i}.rows').read_text().splitlines()
        flags=(folder/f'{i}.evidence').read_bytes()
        require(len(flags)==len(bases)*len(columns)>0,'incomplete product')
        rows=[]
        for line in columns:
            h,k,x=line.split()
            require(int(h)>=4 and int(k)%int(h)==0 and len(x)==48,'bad column')
            rows.append((int(h),bytes.fromhex(x)))
        for j,line in enumerate(bases):
            key,raw,g=line.split()
            x,y=bytes.fromhex(key),bytes.fromhex(raw)
            require(len(x)==36 and sorted(y)==list(range(24)) and
                    0<=int(g)<576,'bad base')
            p,c=group_actions()[int(g)]
            source=[p[36+u]-36 for u in y]
            for t,(h,row) in enumerate(rows):
                z=bytes(c[row[u]] for u in source)
                yield i,j,t,h,flags[j*len(rows)+t],x+z


def physical(folder,data):
    from global_checker_strata import ledger
    done,_=ledger(None)
    model=b''.join(p+c for p,c in group_actions())+b''.join(sorted(done))
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'verify'
        run(['c++','-O3','-std=c++17',ROOT.parent/'global_checker_panel_verify.cpp',
             '-o',exe],check=True)
        p=run([exe,folder],input=model,stdout=-1,check=True)
        require(list(map(int,p.stdout.split()))==
                [data['bases'],data['full_class_count'],38096352,sum(data['outside_all_inputs'].values())],
                'physical counts')
        print('direct check',p.stdout.decode().strip())


def audit(folder):
    data=json.loads(REPORT.read_text())
    lean=(ROOT.parents[2]/'lean/Fto/Lower/GlobalCheckerPanels.lean').read_text()
    block=lean.split('def evidence : List (Nat × Nat × Nat) :=',1)[1].split('def credit',1)[0]
    mask_rows=','.join(f'({h},{m},{n})' for h,m,n in data['masks'])
    require(''.join(block.split())=='['+mask_rows+']','Lean mask mismatch')
    trace,flags=sha256(),sha256()
    unexplored=Counter()
    count=Counter()
    claimed=Counter()
    for _,_,_,h,m,x in stream(folder,data['packages']):
        count[str(h)]+=1
        trace.update(x)
        flags.update(bytes([m]))
        if m:
            claimed[h,m]+=1
        else:
            unexplored[str(h)]+=1
    require(trace.hexdigest()==data['full_states_sha256'] and flags.hexdigest()==data['flags_sha256'],
            'altered positions or evidence')
    require(count==data['classes'] and unexplored==data['outside_all_inputs'] and
            sorted([h,m,n] for (h,m),n in claimed.items())==data['masks'],'count mismatch')
    print('expanded',sum(count.values()),'without receipts',dict(unexplored))
    physical(folder,data)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    audit(parser.parse_args().folder)
