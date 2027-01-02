"""Audit the fixed panel, replayed words and pinned-inventory intersections."""
import gzip,hashlib,json,sys
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,solved,frames
from finalize import canonical,body_actions
from neighbor_seeds import ACTIONS
from extend23 import check
from edge_first import runs,EDGES

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    panel=json.loads((HERE/'panel-v1/panel.json').read_text())['records']
    targets={r['id']:bytes.fromhex(r['state']) for r in panel}
    keys={canonical(s):k for k,s in targets.items()}
    assert len(keys)==len(targets)==12
    for r in panel:
        assert sha(targets[r['id']])==r['id']
        assert play(solved,[int(c,16) for c in r['scramble']])==targets[r['id']]
    # Filter by possible edge image before canonicalizing full states.
    edge_images={bytes(c[s[j]] for j in p[24:36]) for s in targets.values() for p,c in ACTIONS}
    overlap=Counter();rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=None
    def compare(s,label):
        if s[24:36] in edge_images and canonical(s) in keys:overlap[label]+=1
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        for l in f.read_text().splitlines():
            r,i=map(int,l.split()[:2]);b=bytes.fromhex(rows[r][0])
            if b[:12] not in edge_images:continue
            if corners is None:corners=sorted(corner_tree())
            compare(corners[i]+b,'indexed')
    for f in (ROOT/'lower/h200/results/global-gaps-answers.tsv',ROOT/'lower/h200/results/global-gaps-derived.tsv'):
        for l in f.read_text().splitlines():compare(bytes.fromhex(l.split()[0]),f.name)
    for paneldir in (TOP/'residual23',TOP/'residual23/fresh',TOP/'residual23/independent'):
        states=dict(l.split() for l in (paneldir/'targets.tsv').read_text().splitlines())
        for s in states.values():compare(bytes.fromhex(s),'frozen_panels')
    bodies=set()
    for f in [TOP/'residual23/local-bundle-manifest.json',*(TOP/'body_pilot').glob('**/bundle/manifest.json')]:
        for r in json.loads(f.read_text()).values():bodies.add(body_actions(bytes.fromhex(r['body']))[0])
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv', ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        bodies.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in f.read_text().splitlines())
    body_matches=sum(body_actions(s[24:])[0] in bodies for s in targets.values())
    words=dict(l.split() for l in (HERE/'edge-first-v1/baseline-3s.tsv').read_text().splitlines())
    assert words.keys()<=targets.keys()
    hist=Counter();lengths=Counter();out=[]
    for k,w in sorted(words.items()):
        v=tuple(int(c,16) for c in w);s=targets[k]
        assert len(v)<=23 and play(s,v) in frames
        check(s,v);hist[runs(v)]+=1;lengths[len(v)]+=1
        out.append(dict(id=k,length=len(v),runs=runs(v)))
    first=json.loads((HERE/'edge-first-v1/results.json').read_text())
    assert first['solved']==0 and first['targets']==12
    result=dict(targets=len(targets),baseline_solved=len(words),baseline_seven_or_more=sum(n for r,n in hist.items() if r>=7),
        run_histogram=dict(sorted(hist.items())),length_histogram=dict(sorted(lengths.items())),
        edge_first_solved=first['solved'],edge_first_attempts=sum(len(x['attempts']) for x in first['records']),
        edge_first_wall_seconds=first['wall_seconds'],pinned_overlap=dict(overlap),complete_body_matches=body_matches,
        records=out,scope='Run count describes each supplied word. This is a scramble-conditioned panel, not a proof of distance or global novelty. Other live inventories are outside the audit.')
    (HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='records'})
if __name__=='__main__':main()
