"""Replay handed-off scrambles and short solutions in two regular FTO models."""
import csv
import json
import re
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from single_target import check_solution, convert, fmt, group_actions, require, step
from single_target_screen import cases

def check(folder,union=None,expected=None):
    with TemporaryDirectory() as td:
        records=cases(folder/'targets.tsv',Path(td))
        found={}
        for row in (folder/'answers.tsv').read_text().splitlines():
            i,h,s=row.split('\t')
            require(i not in found and i in records,'unknown or duplicate label')
            path,x,u=records[i]
            require(h==x.hex() and re.fullmatch('[0-9a-f]+',s),'wrong state or word')
            found[i]=check_solution(path,[int(k,16) for k in s],23)
        unanswered=(folder/'pending.tsv').read_text().splitlines()
        require(unanswered==[p.read_text().strip() for i,(p,_,_)in records.items() if i not in found],
                'wrong unresolved queue')
        if union is not None:
            for i,(p,x,w) in records.items():
                key=min(step(c,step(x,s)) for s,c in group_actions())
                require(key not in union,'symmetry-equivalent targets')
                union.add(key)
                require(i not in expected,'duplicate id across batches')
                expected[i]=(x.hex(),fmt(w),found.get(i,{}).get('solution',''))
        return dict(targets=len(records),solved=len(found),pending=len(unanswered),
                    lengths=dict(sorted(Counter(z['turns'] for z in found.values()).items())))

def csv_check(path,expected):
    def encode(text):return fmt([convert.move(n) for n in text.split()])
    todo=expected.copy()
    with path.open(newline='') as f:
        for row in csv.DictReader(f):
            i=row['candidate']
            require(i in todo,'duplicate or unexpected CSV label')
            h,u,y=todo.pop(i)
            require(h==row['state_hex'] and encode(row['scramble'])==u==row['native_scramble']
                    and encode(row['solution'])==y==row['native_solution'],'CSV state or word')
            require(str(len(u))==row['input_turns'] and row['solution_turns']==(str(len(y)) if y else ''),
                    'CSV turn count')
    require(not todo,'omitted CSV records')

if __name__=='__main__':
    import argparse
    require(__debug__,'enable checks')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folders',nargs='*',type=Path,default=[Path(__file__).resolve().parent/'results/single-target'])
    ap.add_argument('--csv',type=Path)
    args=ap.parse_args()
    union=set();expected={}
    for folder in args.folders:print(json.dumps(check(folder,union,expected),sort_keys=True))
    if args.csv:csv_check(args.csv,expected)
    print('Distinct symmetry classes',len(union))
