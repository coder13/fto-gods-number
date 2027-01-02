"""Audit the bounded independent-body calibration and its staged retry variant."""
from collections import Counter,defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'residual23'))
from finalize import canonical
from short_receipts import play,frames
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def sha(b): return hashlib.sha256(b).hexdigest()
def read(path): return dict(l.split() for l in path.read_text().splitlines())
def main():
    p=HERE/'calibration'
    targets={k:bytes.fromhex(v) for k,v in read(p/'targets.tsv').items()}
    coords={k:(int(b),int(c)) for k,b,c in (l.split() for l in (p/'coordinates.tsv').read_text().splitlines())}
    assert set(targets)==set(coords) and len(targets)==256
    for k,s in targets.items(): assert len(s)==60 and sha(s)==k
    baseline=read(p/'words.tsv') | read(p/'retry.tsv')
    stages={}
    times={}
    for name in ('stage50','stage250','stage3','stage15'):
        words=read(p/(name+'.tsv'))
        assert not stages.keys() & words.keys()
        stages.update(words)
        for l in (p/(name+'.log')).read_text().splitlines():
            k,ok,t=l.split()
            assert (ok=='True')==(k in words)
            times[k]=float(t)
    assert set(baseline)==set(stages)==set(targets)==set(times)
    for words in (baseline,stages):
        for k,w in words.items():
            word=tuple(int(c,16) for c in w)
            assert len(word)<=23 and play(targets[k],word) in frames
            check(targets[k],word)
    keys={canonical(s) for s in targets.values()}
    assert len(keys)==len(targets)
    prior_dir=HERE.parent/'residual23'
    indexed={bytes.fromhex(l) for l in gzip.decompress((prior_dir/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    prior_panels=set()
    for name in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv'):
        prior_panels.update(canonical(bytes.fromhex(v)) for v in read(prior_dir/name).values())
    bundle=json.loads((prior_dir/'local-bundle-manifest.json').read_text())
    from finalize import body_actions
    bodies={body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values()}
    from model import corner_tree
    corners=set(corner_tree())
    global_manifest=json.loads(gzip.decompress((prior_dir/'fresh/target11-manifest.json.gz').read_bytes()))
    global_keys=set(global_manifest['universe'])
    def global_key(s): return sha(min(transform(s,p,c) for p,c in ACTIONS))
    report={
      'scope':'256 targets, 64 corners in each of four preselected bodies; no complete body',
      'targets':len(targets),'distinct_full_state_orbits':len(keys),
      'overlap_frozen_index':len(keys & indexed),
      'overlap_frozen_panels':len(keys & prior_panels),
      'overlap_frozen_complete_bodies':sum(s[24:] in bodies and s[:24] in corners for s in keys),
      'overlap_frozen_global_universe':sum(global_key(s) in global_keys for s in targets.values()),
      'baseline_lengths':dict(sorted(Counter(map(len,baseline.values())).items())),
      'staged_lengths':dict(sorted(Counter(map(len,stages.values())).items())),
      'baseline_seconds':{},
      'staged_seconds':{},
      'per_body':{}
    }
    def wall(name):
        return float((p/name).read_text().splitlines()[0].split()[1])
    for name,file in [('initial','time.log'),('retry','retry-time.log')]:
        report['baseline_seconds'][name]=wall(file)
    for name in ('stage50','stage250','stage3','stage15'):
        report['staged_seconds'][name]=wall(name+'-time.log')
    baseline_times=[]
    for name in ('run.log','retry.log'):
        for l in (p/name).read_text().splitlines():
            k,ok,t=l.split()
            baseline_times.append(float(t))
    assert len(baseline_times)==len(targets)+1
    report['baseline_timed_solve_and_replay_sum']=round(sum(baseline_times),3)
    report['baseline_seconds']['sum']=sum(report['baseline_seconds'].values())
    report['staged_seconds']['sum']=sum(report['staged_seconds'].values())
    report['staged_timed_solve_and_replay_sum']=round(sum(times.values()),3)
    for b in sorted({v[0] for v in coords.values()}):
        ids={k for k,(body,_) in coords.items() if body==b}
        report['per_body'][str(b)]=dict(targets=len(ids),baseline_solved=len(ids&baseline.keys()),
          staged_solved=len(ids&stages.keys()),staged_timed_seconds=round(sum(times[k] for k in ids),3))
    print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__': main()
