"""Check the selected symmetry classes jointly and price the filter globally."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from global_checker_demand import OUT,ROOT,SPEC,TOTAL,head,require
from global_checker_demand_grid import replay
from global_checker_demand_index import SNAP
from model import allow,play,frames

REPORT=ROOT/'global-checker-demand-slack.json'


def volume(info):
    # Every fixed prefix bijects *oriented* positions. Average over
    # orientations before dividing by 12. The weights count labelled
    # normal prefixes, with no prefix sharing or early termination.
    m=info['joint_ring']
    counts=[1]*16
    out=[]
    for n in range(1,24):
        accepted=sum(m[i][j] for i in range(9) for j in range(9) if n+i+j<=23)
        mean,remainder=divmod(sum(counts)*accepted,TOTAL)
        out.append([n,sum(counts),accepted,mean,remainder])
        counts=[sum(v*allow[16*i+j] for i,v in enumerate(counts)) for j in range(16)]
    require(all(r[2]==TOTAL for r in out[:9]) and out[9][2]<TOTAL and
            out[-1][2]==11520,'global boundary')
    require(2*sum(info['one_class'][7:])*1000000<TOTAL,'union bound')
    return out


def inputs(folder,queue):
    info=json.loads(SNAP.read_text())
    require(sha256(queue.read_bytes()).hexdigest()==info['queue_sha256'] and
            sha256((folder/'table').read_bytes()).hexdigest()==info['table_sha256'],'input mismatch')
    states=[bytes.fromhex(t.split()[-1]) for t in queue.read_text().splitlines()]
    require(len(states)==len(set(states))==info['outside_panel_evidence'],'queue')
    return states


def inspect(states,budget,result):
    lines=result.decode().splitlines()
    head(lines)
    bodies={x[24:] for x in states}
    require(lines[-budget-2]==f'input {len(states)} {len(bodies)} 25 5501','shape')
    work=[]
    for d,t in enumerate(lines[-budget-1:]):
        tag,depth,n,v=t.split()
        require(tag=='depth' and int(depth)==d,'bad depth')
        work.append([int(n),int(v)])
    hits=set()
    answers=set()
    by_length=Counter()
    for line in lines[3:-budget-2]:
        x,w=replay(line)
        require(len(w)<=budget and (x,tuple(w)) not in hits,'duplicate result')
        hits.add((x,tuple(w)))
        answers.add(x)
        by_length[len(w)]+=1
        # Check for solutions with the right body but a different
        # corner assignment directly against every requested member.
        for s in states:
            if s[24:]==x[24:]:
                require((play(s,w) in frames)==(x==s),'inverse recovery')
    require(not answers.intersection(states),'found an answer, update the ledger')
    return dict(sha256=sha256(result).hexdigest(),work=work,tests=sum(x[1] for x in work),
                solution_lengths=dict(sorted(by_length.items())),starts=len(answers),
                selected_bodies_hit=len({x[24:] for x in answers}&bodies),
                selected_states_hit=len(answers.intersection(states))),hits


def audit(states,first,second):
    a,s=inspect(states,14,first)
    b,t=inspect(states,15,second)
    require(s=={(x,w) for x,w in t if len(w)<=14},'changing the limit lost a short answer')
    report=dict(states=len(states),bodies=len({x[24:] for x in states}),
                edges=len({x[24:36] for x in states}),through14=a,through15=b,
                length_prefixes_accepted_floor_remainder=volume(json.loads(OUT.read_text())))
    return json.dumps(report,indent=2)+'\n'


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('queue',type=Path)
    args=p.parse_args()
    states=inputs(args.folder,args.queue)
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'slack'
        run(['c++','-O3','-std=c++17',ROOT.parent/'global_checker_demand_slack.cpp',
             '-o',exe],check=True)
        report=audit(states,*(run([exe,args.folder/'table',str(b)],input=SPEC+b''.join(states),
                                   stdout=-1,check=True).stdout for b in (14,15)))
    require(REPORT.read_text()==report,'slack result changed')
    print(report)
