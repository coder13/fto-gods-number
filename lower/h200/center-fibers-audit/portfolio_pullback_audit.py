"""Replay the five-run bank and independently compute exact entrance-mask intersections."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_route import A,End
from global_checker_guard_slice_seeds import S
from global_checker_unseamed_three_run import act
from model import frames,identity,moves,solved,step,play
from extend23 import check
from portfolio_pullback import part,targets

def main():
    corners=sorted(step(solved,p)[:24] for p in End(A).core)
    ci={c:i for i,c in enumerate(corners)}
    manifest=json.loads((HERE/'four-run-body-panel-manifest.json').read_text())
    bodies={(r['slice'],r['sample']):bytes.fromhex(r['body']) for r in manifest['bodies']}
    prior=json.loads((HERE/'portfolio-pullback.json').read_text())['rows']
    raw=gzip.decompress((HERE/'portfolio-five-certificates.json.gz').read_bytes())
    bank={}
    checked=0
    for record in json.loads(raw)['destinations']:
        body=bytes.fromhex(record['body'])
        words={int(i):[int(c,16) for c in w] for i,w in record['words'].items()}
        for i,w in words.items():
            check(corners[i]+body,w,21)
            checked+=1
        assert body not in bank
        bank[body]=words
    k=targets()
    def enters(body):
        state=bytes(24)+body
        return any(part(bytes(state[i] for i in sites)) in k[s] for s,sites in enumerate(S))
    actions={}
    for i in range(16):
        for j in range(16):
            if i%8!=j%8:actions.setdefault(step(moves[i],moves[j]),(i,j))
    rows=[];masks=[];used=set()
    for r in prior:
        key=r['slice'],r['sample']; body=bodies[key]
        assert not any(enters(step(bytes(24)+body,p)[24:]) for p in [identity,*moves])
        pulls=[];routes=[]
        for p,w in actions.items():
            db=step(bytes(24)+body,p)[24:]
            if not enters(db):continue
            routes.append(list(w));used.add(db)
            words=bank[db]
            pull={i for i,c in enumerate(corners) if ci[act(c,p[:24])] in words}
            pulls.append(pull)
            masks.append(dict(slice=key[0],sample=key[1],entrance=list(w),
                         destination_body=db.hex(),
                         mask=sum(1<<i for i in pull).to_bytes(1440,'little').hex()))
            for i in sorted(pull)[::max(1,len(pull)//4)]:
                di=ci[act(corners[i],p[:24])]
                sol=list(w)+words[di]
                check(corners[i]+body,sol,23)
        assert routes[:2]==r['entrances']
        pairs=[]
        for i,j in combinations(range(len(pulls)),2):
            a,b=pulls[i],pulls[j]
            pairs.append(dict(routes=[i,j],both_success=len(a&b),
                both_miss=11520-len(a|b),
                independent_miss_reference=(11520-len(a))*(11520-len(b))/11520))
        rows.append(dict(slice=key[0],sample=key[1],entrances=routes,
                         success=[len(a) for a in pulls],first_pair=pairs[0],
                         best_pair=min(pairs,key=lambda r:(r['both_miss'],r['routes'])),
                         pairwise=pairs,all_route_miss=11520-len(set.union(*pulls))))
    assert used==set(bank)
    maskraw=json.dumps(masks,separators=(',',':')).encode()
    (HERE/'portfolio-five-pullback-masks.json.gz').write_bytes(gzip.compress(maskraw,mtime=0))
    return dict(rows=rows,destination_bodies=len(bank),dual_replayed=checked,
                certificate_sha256=sha256(raw).hexdigest(),mask_sha256=sha256(maskraw).hexdigest(),
                scope='Four frozen source bodies, all eligible two-turn entrances into K. '
                      'Short certificates use five checkerboard runs, both orders and all frames. '
                      'Missing bits are catalogue misses, not unrestricted distance exclusions.')
if __name__=='__main__':
    print(json.dumps(main(),indent=2))
