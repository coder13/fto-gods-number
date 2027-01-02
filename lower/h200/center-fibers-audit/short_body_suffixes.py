"""Exhaust all <=5-turn body-preserving suffixes for the frozen witness panel."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_route import A,End
from global_checker_unseamed_three_run import act
from model import identity,moves,frames,solved,step,play,undo
from extend23 import check

def main():
    corners=sorted(step(solved,p)[:24] for p in End(A).core)
    ci={c:i for i,c in enumerate(corners)}
    bodies={(r['slice'],r['sample']):bytes.fromhex(r['body'])
            for r in json.loads((HERE/'four-run-body-panel-manifest.json').read_text())['bodies']}
    best={k:{} for k in bodies}
    def add(k,i,w):
        w=tuple(w)
        assert len(w)<=23 and play(corners[i]+bodies[k],w) in frames
        if i not in best[k] or len(w)<len(best[k][i]):best[k][i]=w
    with gzip.open(HERE/'four-run-body-panel.tsv.gz','rt') as f:
        for line in f:
            s,n,i,d,w=line.split()
            assert len(w)==int(d)
            add((int(s),int(n)),int(i),(int(c,16) for c in w))
    meta=json.loads((HERE.parent/'results/global-checker-five-run-join.json').read_text())
    for r in meta['bodies']:
        with gzip.open(HERE.parent/f"results/global-checker-five-run-s{r['slice']}.tsv.gz",'rt') as f:
            for line in f:
                fields=line.rstrip('\n').split('\t')
                if fields[1]=='-':continue
                i,d,_,_,w=fields
                assert len(w)==int(d)
                add((r['slice'],r['sample']),int(i),(int(c,16) for c in w))
    with gzip.open(HERE/'pi-panel-receipts.jsonl.gz','rt') as f:
        ids={}
        for line in f:
            r=json.loads(line);ids[r['id']]=r
            if r['status']=='verified':
                add((r['slice'],r['sample']),r['corner'],(int(c,16) for c in r['word']))
    for src in json.loads((HERE/'pi-panel-extra-witnesses.json').read_text()):
        for r in src['verified']:
            t=ids[r['id']]
            add((t['slice'],t['sample']),t['corner'],(int(c,16) for c in r['word']))
    for r in json.loads((HERE/'pi-window-shortening.json').read_text())['improved_witnesses']:
        t=ids[r['id']]
        add((t['slice'],t['sample']),t['corner'],(int(c,16) for c in r['word']))
    minima={k:min(map(len,v.values())) for k,v in best.items()}
    limit=23-min(minima.values())
    assert limit==5
    assert all(step(step(p,p),p)==identity for p in moves)

    # A shortest word has no consecutive turns of the same face.
    # Keep the cheapest word for each distinct edge-fixing permutation.
    edgefix={}
    visited=Counter()
    def walk(p,w,last):
        visited[len(w)]+=1
        if p[24:36]==identity[24:36]:
            if p not in edgefix or len(w)<len(edgefix[p]):edgefix[p]=w
        if len(w)==limit:return
        for m,q in enumerate(moves):
            if m%8==last:continue
            walk(q.translate(p+bytes(256-len(p))),w+(m,),m%8)
    walk(identity,(),-1)
    rows=[]
    improvements=[]
    for k,body in sorted(bodies.items()):
        loops={}
        for p,w in edgefix.items():
            if step(bytes(24)+body,p)[24:]!=body:continue
            cp=p[:24]
            if cp not in loops or len(w)<len(loops[cp]):loops[cp]=w
        updated=dict(best[k])
        for i,w in best[k].items():
            for cp,v in loops.items():
                if len(w)+len(v)>23:continue
                j=ci[act(corners[i],cp)]
                cand=tuple(undo(v))+w
                if j not in updated or len(cand)<len(updated[j]):
                    updated[j]=cand
        changed=[i for i,w in updated.items() if len(w)<len(best[k].get(i,range(24)))]
        for i in sorted(changed):
            w=updated[i]
            check(corners[i]+body,w,23)
            improvements.append(dict(slice=k[0],sample=k[1],corner=i,
                                     word=''.join(format(m,'x') for m in w)))
        rows.append(dict(slice=k[0],sample=k[1],min_seed=minima[k],
                         preserving_corner_actions=len(loops),
                         before23=len(best[k]),after23=len(updated),changed=len(changed)))
    raw=json.dumps(improvements,separators=(',',':')).encode()
    (HERE/'short-body-suffix-improvements.json').write_bytes(raw+b'\n')
    return dict(max_suffix_turns=limit,words_visited_by_length=dict(sorted(visited.items())),
                distinct_edge_fixing_permutations=len(edgefix),
                min_seed_histogram=dict(sorted(Counter(minima.values()).items())),
                rows=rows,changed=len(improvements),
                scope='All physical suffixes of at most five turns that preserve the complete body, '
                      'applied to the named frozen witness panel. Shortest words omit consecutive '
                      'turns of one face. No claim about unknown cheaper seeds or body-changing routes.')
if __name__=='__main__':
    print(json.dumps(main(),indent=2))
