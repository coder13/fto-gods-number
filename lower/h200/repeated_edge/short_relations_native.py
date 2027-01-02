"""Enumerate exact six-turn action substitutions and count local pruning."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import identity, moves, step
from local_relations_dfa import counts


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('five_rules',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists() or a.output.with_suffix('.tsv').exists():p.error('fresh output required')
    start=time.perf_counter()
    five=[tuple(int(c,16) for c in l.split()[0]) for l in a.five_rules.read_text().splitlines()]
    if len(five)!=944:raise ValueError('five-rule count')
    bad5=set(five)
    comm=[[step(moves[i],moves[j])==step(moves[j],moves[i])
           for j in range(8)] for i in range(8)]
    data=b''.join(moves)+bytes(int(x) for row in comm for x in row)
    with tempfile.TemporaryDirectory(prefix='fto-relations-') as d:
        d=Path(d);(d/'input').write_bytes(data)
        subprocess.run(['c++','-O3','-std=c++17',
                        str(Path(__file__).with_name('short_relations_native.cpp')),
                        '-o',str(d/'scan')],check=True)
        with (d/'rules').open('wb') as out:
            r=subprocess.run([str(d/'scan'),str(d/'input'),'6'],stdout=out,
                             stderr=subprocess.PIPE,check=True)
        total,duplicates=map(int,r.stderr.split())
        rules=[]
        for line in (d/'rules').open():
            u,v=line.split();x=tuple(int(c,16) for c in u)
            if len(x)!=6 or any(x[i:i+5] in bad5 for i in range(2)):continue
            y=tuple(int(c,16) for c in v) if v!='-' else ()
            def action(w):
                q=identity
                for m in w:q=step(q,moves[m])
                return q
            if len(y)>len(x) or action(x)!=action(y):raise ValueError('rule action')
            rules.append((x,y))
    base=[]
    for x in range(16):
        for y in range(16):
            f,g=x%8,y%8
            if f==g or (comm[f][g] and f>g):base.append((x,y))
            if f!=g:
                for z in range(16):
                    if z%8==f and comm[f][g]:base.append((x,y,z))
    plain,_=counts(base,23)
    five_count,_=counts(base+five,23)
    six_count,states=counts(base+five+[x for x,_ in rules],23)
    raw=''.join(''.join(format(m,'x') for m in x)+'\t'+
                (''.join(format(m,'x') for m in y) or '-')+'\n'
                for x,y in sorted(rules)).encode()
    a.output.with_suffix('.tsv').write_bytes(raw)
    result=dict(scope='Full-site substitutions, shortest then face-lex order. '
                      'Counts are candidate spellings, not unique states.',
                enumerated=total,duplicates=duplicates,new_six_rules=len(rules),
                rules_sha256=hashlib.sha256(raw).hexdigest(),
                five_rules_sha256=hashlib.sha256(a.five_rules.read_bytes()).hexdigest(),
                automaton_states=states,trace_counts=plain,five_counts=five_count,
                six_counts=six_count,seconds=time.perf_counter()-start)
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print({k:result[k] for k in ('enumerated','duplicates','new_six_rules','seconds')})
    for d in (8,14,23):print(d,six_count[d]/plain[d],six_count[d]/five_count[d])
if __name__=='__main__':main()
