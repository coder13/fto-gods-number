"""Measure two portfolio entrances using a five-run, 21-turn certificate bank."""
from itertools import combinations
from hashlib import sha256
from pathlib import Path
from time import monotonic
import argparse,gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from global_checker_five_run_join import Transport,join
from global_checker_five_run_preflight import edge_index
from global_checker_unseamed_three_run import act
from model import frames,moves,rotations,solved,step,play,undo
from extend23 import check,rename
from portfolio_pullback import part,targets

def main(n):
    t0=monotonic()
    manifest=json.loads((HERE/'four-run-body-panel-manifest.json').read_text())
    bodies={(r['slice'],r['sample']):bytes.fromhex(r['body']) for r in manifest['bodies']}
    prior=json.loads((HERE/'portfolio-pullback.json').read_text())['rows'][:n]
    ends=[End(A),End(B)]
    tr=[Transport(e,S[s]) for s,e in enumerate(ends)]
    corners=sorted(step(solved,p)[:24] for p in ends[0].core)
    ci={c:i for i,c in enumerate(corners)}
    k=targets()
    def enters(body):
        state=bytes(24)+body
        return any(part(bytes(state[i] for i in sites)) in k[s] for s,sites in enumerate(S))
    actions={}
    for i in range(16):
        for j in range(16):
            if i%8!=j%8:actions.setdefault(step(moves[i],moves[j]),(i,j))
    for r in prior:
        body=bodies[r['slice'],r['sample']]
        assert not any(enters(step(bytes(24)+body,p)[24:]) for p in [bytes(range(60)),*moves])
        routes=[list(w) for p,w in actions.items() if enters(step(bytes(24)+body,p)[24:])]
        assert routes[:2]==r['entrances']
        r['entrances']=routes
    destinations={}
    for r in prior:
        key=r['slice'],r['sample']; body=bodies[key]
        for word in r['entrances']:
            p=step(moves[word[0]],moves[word[1]])
            db=step(bytes(24)+body,p)[24:]
            destinations.setdefault(db,{})
    setup=monotonic()-t0
    for side in range(2):
        left,right=ends[side],ends[1-side]
        idx=edge_index(left,right)
        for body,best in destinations.items():
            found,_=join(bytes(24)+body,left,right,side,idx,tr,21,ci)
            for ix,(cost,path) in found.items():
                if ix not in best or cost<best[ix][0]:best[ix]=(cost,side,path)
        del idx
    records=[]
    for body,best in destinations.items():
        words={}
        for ix,(cost,side,path) in sorted(best.items()):
            c,i,d,j,e,k,f,l,g,m,rr=path
            left,right=ends[side],ends[1-side]
            w=left.path(81*c+i)+right.path(81*d+j)+left.path(81*e+k)+right.path(81*f+l)+left.path(81*g+m)
            assert len(w)==cost and step(play(solved,w),rotations[rr])==corners[ix]+body
            sol=rename(rotations[rr],undo(w))
            check(corners[ix]+body,sol,21)
            words[ix]=''.join(format(v,'x') for v in sol)
        records.append(dict(body=body.hex(),words=words))
        destinations[body]=words
    raw=json.dumps(dict(destinations=records),separators=(',',':')).encode()
    (HERE/'portfolio-five-certificates.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    return dict(destination_bodies=len(records),
                dual_replayed=sum(len(r['words']) for r in records),
                certificate_sha256=sha256(raw).hexdigest(),
                setup_seconds=round(setup,3),total_seconds=round(monotonic()-t0,3),
                scope='Five-run <=21 certificates for the destination bodies of all '
                      'eligible two-turn entrances from the frozen source selection.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sources',type=int,default=4)
    args=p.parse_args()
    assert 1<=args.sources<=4
    print(json.dumps(main(args.sources),indent=2))
