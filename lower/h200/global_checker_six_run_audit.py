"""Replay the selected six-run controls and check planted positive recovery."""
from collections import Counter
from hashlib import sha256
from time import monotonic
import gzip,json
from global_checker_five_run_join import Transport
from global_checker_six_run_control import join_tuple
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_route import A,B,End
from extend23 import check
from model import solved,step,play,rotations

def main():
    start=monotonic()
    a,b=End(A),End(B)
    corners=sorted(step(solved,p)[:24] for p in a.core)
    ids={c:i for i,c in enumerate(corners)}
    meta=json.loads((ROOT/'results/global-checker-six-run-control.json').read_text())
    five=json.loads((ROOT/'results/global-checker-five-run-join.json').read_text())
    replay=[]
    for row,old in zip(meta['bodies'],five['bodies']):
        assert row['slice']==old['slice']
        body=bytes.fromhex(old['body'])
        prior={}
        for line in gzip.open(ROOT/f"results/global-checker-five-run-s{row['slice']}.tsv.gz",'rt'):
            v=line.strip().split('\t')
            if v[1]!='-':prior[int(v[0])]=int(v[1])
        raw=gzip.open(ROOT/f"results/global-checker-six-run-control-s{row['slice']}.tsv.gz",'rb').read()
        assert sha256(raw).hexdigest()==row['ledger_sha256']
        lines=raw.decode().splitlines()
        assert len(lines)==11520
        hist=Counter()
        for ix,line in enumerate(lines):
            v=line.split('\t');assert int(v[0])==ix
            if v[1]=='-':continue
            cost=int(v[1]);word=[int(c,16) for c in v[4]]
            assert len(word)==cost<=23
            check(corners[ix]+body,word,23)
            hist['replayed']+=1
            hist['overlap']+=ix in prior
            hist['new23']+=ix not in prior
            hist['new21']+=cost<=21 and prior.get(ix,255)>21
        assert hist['replayed']==row['covered23']
        assert hist['overlap']==row['overlap_five23']
        assert hist['new23']==row['new_vs_five23']
        assert hist['new21']==row['new_vs_five21']
        replay.append(dict(slice=row['slice'],**hist))
    transports=[Transport(end,S[side]) for side,end in enumerate((a,b))]
    controls=[]
    for side,(left,right) in enumerate(((a,b),(b,a))):
        def small(end):
            return [i for i in range(933120) if 1<=end.depth[i]<=2]
        l,r=small(left),small(right)
        ix=(l[3],r[7],l[11],r[19],l[23],r[29])
        c,i=divmod(ix[0],81);d,j=divmod(ix[1],81)
        e,k=divmod(ix[2],81);f,m=divmod(ix[3],81)
        g,n=divmod(ix[4],81);h,o=divmod(ix[5],81)
        word=sum((end.path(v) for end,v in zip((left,right,left,right,left,right),ix)),[])
        target=step(play(solved,word),rotations[3])
        found,stats=join_tuple(target,side,3,(i,j,k,m,n,o),left,right,transports,ids,len(word))
        assert not stats['stopped'] and ids[target[:24]] in found
        cost,_=found[ids[target[:24]]]
        assert cost<=len(word)
        controls.append(dict(side=side,known=len(word),recovered=cost))
    return dict(replay=replay,planted_controls=controls,seconds=round(monotonic()-start,3),
                scope='Independent physical replay and overlap audit. Planted positives '
                      'check the chosen tuple join, not completeness across six-run tuples.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
