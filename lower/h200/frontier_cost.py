"""Measure target-23 gate retention and bound delayed record construction.

Reads complete or partial search folders. No absence implies a solution
or an exclusion. These are operation counts, not traffic or timing.
"""
from argparse import ArgumentParser
from pathlib import Path

from model import allow,play,require,solved
from run import check_receipt,parse,preceding,prefix_count,read,receipt


def count(plan,record):
    # Levels hold parent counts before expanding each layer. At depth 12
    # the complete unfiltered word tree still gives the exact number of
    # tested candidates. Later parents allow 12 or 14 moves each.
    a,b,_=record['begin']
    split=plan['split']
    first=plan['depth']-plan['radius']-split
    tested=preceding(plan,b,first)-preceding(plan,a,first)
    layers=record['expanded'][first:]
    require(0<=layers[0]<=tested,'impossible first filter')
    degree=[sum(allow[16*i:16*i+16]) for i in range(16)]
    require(all(y<=max(degree)*x for x,y in zip(layers,layers[1:])),
            'impossible continuation count')
    # A goal may be emitted even if the continuation was rejected.
    # Charge every raw hit (even a short one) to make the bound conservative.
    minimum=tested+min(degree)*sum(layers)
    avoided=minimum-sum(layers)-record['count']
    return 1,tested,layers[0],minimum,avoided


def measure(folder):
    plan=read(folder/'plan.json')
    require(plan['depth']==23 and plan['radius']==11 and plan['split']==4
            and plan['orbit'] and not plan['pair'] and plan['shards']==prefix_count(plan),
            'expected depth-23 split-4 orbit target')
    start=play(solved,parse(plan['base']))
    for file in sorted(folder.glob('[0-9]*.json')):
        i=int(file.stem)
        require(0<=i<plan['shards'] and file==receipt(folder,i),'noncanonical opening')
        record=read(file)
        check_receipt(plan,i,record,start)
        yield count(plan,record)


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('folders',nargs='+',type=Path)
    args=ap.parse_args()
    require(len(set(p.resolve() for p in args.folders))==len(args.folders),'duplicate folder')
    rows=[]
    for folder in args.folders:
        values=tuple(map(sum,zip(*measure(folder))))
        require(values,'empty folder')
        print(folder.name,*values,flush=True)
        rows.append(values)
    n,tested,passed,minimum,avoided=map(sum,zip(*rows))
    print('openings',n,'tested at first gate',tested,'retained',passed,
          'fraction',passed/tested)
    print('from first gate through terminal level, at least',minimum,
          'candidates, at least',avoided,'child constructions avoidable')


if __name__=='__main__':
    main()
