"""Construct short body-colour-preserving scrambles from 7+6 collisions and symmetries."""
import argparse,collections,hashlib,json,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import allow,frames,group_actions,identity,moves,play,rotations,solved,step,undo
from extend23 import check,inverse
from inverse_six_test import conjugate

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('prior',type=Path);ap.add_argument('output',type=Path);ap.add_argument('report',type=Path)
    ap.add_argument('--extra',type=Path,help='additional collision scrambles to expand')
    a=ap.parse_args()
    if a.output.exists() or a.report.exists():ap.error('fresh outputs required')
    start=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'tables').write_bytes(solved+b''.join(moves)+allow)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'corner_collision_seven.cpp'),'-o',str(d/'gen')],check=True)
        run=subprocess.run([d/'gen',d/'tables',d/'loops','6'],check=True,capture_output=True,text=True)
        words=[tuple(int(c,16) for c in s) for s in (d/'loops').read_text().splitlines()]
    if a.extra:
        words.extend(tuple(int(c,16) for c in s) for s in a.extra.read_text().splitlines())
    generated=time.perf_counter()
    bank={}
    def put(x,w):
        if x[24:]!=solved[24:] or len(w)>23:raise ValueError('invalid loop')
        c=x[:24]
        if c not in bank or (len(w),w)<(len(bank[c]),bank[c]):bank[c]=w
    for line in a.prior.read_text().splitlines():
        w=tuple(int(c,16) for c in line);put(play(solved,w),w)
    prior=len(bank)
    base=[]
    for w in words:
        x=play(solved,w)
        check(x,undo(w),14)
        base.append((x,w));put(x,w)
    normalized=[]
    for p,c in group_actions():
        frame=step(c,step(solved,p))
        r=rotations[frames.index(frame)]
        q=step(p,inverse(r))
        if step(c,step(solved,q))!=solved:raise ValueError('normalization')
        rename=conjugate(q)
        normalized.append((q,c,rename))
    if len({r[0] for _,_,r in normalized})!=16:raise ValueError('first-turn orbit')
    for x,w in base:
        for q,c,r in normalized:
            y=step(c,step(x,q))
            # Evaluate only the winning witness in full after all candidates.
            v=tuple(r[m] for m in w)
            put(y,v)
    expanded=time.perf_counter()
    for c,w in bank.items():
        x=c+solved[24:]
        if play(solved,w)!=x:raise ValueError('transporter replay')
        check(x,undo(w))
    raw=''.join(''.join(f'{m:x}' for m in w)+'\n' for c,w in sorted(bank.items())).encode()
    a.output.write_bytes(raw)
    report=dict(scope='Constructive subset of corner actions, not exhaustive shortest distances.',
       prior_sha256=hashlib.sha256(a.prior.read_bytes()).hexdigest(),prior_actions=prior,
       extra_sha256=hashlib.sha256(a.extra.read_bytes()).hexdigest() if a.extra else None,
       collision_words=len(words),normalized_symmetries=len(normalized),actions=len(bank),
       length_histogram=dict(sorted(collections.Counter(map(len,bank.values())).items())),
       sha256=hashlib.sha256(raw).hexdigest(),native=run.stderr.strip(),
       seconds=dict(generate=generated-start,expand=expanded-generated,
                    dual_verify=time.perf_counter()-expanded,total=time.perf_counter()-start))
    a.report.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
