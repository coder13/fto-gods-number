"""Intersect the score-14 tail with the complete stabilizer-four-and-up index."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile

from global_checker_demand import OUT,ROOT,SPEC,demand,head,require
from global_checker_panel_replay import REPORT,stream

SNAP=ROOT/'global-checker-demand-index.json'


def audit(folder,index,export=None):
    info=json.loads(REPORT.read_text())
    source=json.loads(OUT.read_text())
    require(sha256((folder/'table').read_bytes()).hexdigest()==source['table_sha256'],'demand hash')
    trace=sha256()
    marks=bytearray()
    orders=bytearray()
    allpairs,seen,balanced=Counter(),Counter(),Counter()
    out=[]
    with TemporaryFile() as states,TemporaryFile() as answer:
        states.write(SPEC)
        for _,_,_,h,m,x in stream(index,info['packages']):
            trace.update(x)
            marks.append(m)
            orders.append(h)
            states.write(x)
        require(trace.hexdigest()==info['full_states_sha256'] and
                sha256(marks).hexdigest()==info['flags_sha256'] and
                Counter(map(str,orders))==info['classes'],'panel data')
        states.seek(0)
        run([folder/'join',folder/'table','query'],stdin=states,stdout=answer,check=True)
        answer.seek(0)
        head([answer.readline().decode().strip() for _ in range(3)])
        for j,(h,m,line) in enumerate(zip(orders,marks,answer,strict=True)):
            a,b=sorted(demand(tuple(map(int,line.split()))))
            require(a+b<=14,'unexpected score')
            allpairs[a+b]+=1
            if a+b<14:continue
            if a==7:balanced[h]+=1
            seen[a,b,h,int(bool(m))]+=1
            if not m:
                states.seek(len(SPEC)+60*j)
                x=states.read(60)
                out.append(f'{a}\t{b}\t{h}\t{x.hex()}\n')
    require(balanced=={int(k):n for k,n in source['seven_seven']['state_classes'].items()
                       if int(k)>=4},'high-symmetry 7+7')
    text=''.join(out)
    if export: export.write_text(text)
    return dict(positions_sha256=info['full_states_sha256'],flags_sha256=info['flags_sha256'],
                table_sha256=source['table_sha256'],scores=dict(sorted(allpairs.items())),
                peak_split_order_covered_count=[[*k,n] for k,n in sorted(seen.items())],
                outside_panel_evidence=len(out),queue_sha256=sha256(text.encode()).hexdigest())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path,help='lookup folder built by global_checker_demand.py')
    p.add_argument('index',type=Path,help='verified export of global_checker_panel_index.py')
    p.add_argument('--export',type=Path,help='two sorted demands, order, state (no solution supplied)')
    p.add_argument('--emit',type=Path)
    args=p.parse_args()
    result=json.dumps(audit(args.folder,args.index,args.export),indent=2)+'\n'
    if args.emit:args.emit.write_text(result)
    else:require(result==SNAP.read_text(),'queue changed')
    print(result)
