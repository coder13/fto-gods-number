"""Freeze legal completions in the three deficient edge orbits."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'body_pilot'),str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import solved,moves,play,frames
from neighbor_seeds import ACTIONS
from finalize import canonical,body_actions
from extend23 import check
EDGES=['018945ba2376','0198465b32a7','0231784b956a']
def sha(b):return hashlib.sha256(b).hexdigest()
def main(out):
    out.mkdir(parents=True,exist_ok=False)
    images={}
    for i,e in enumerate(EDGES):
        raw=bytes(range(24))+bytes(24+int(c,16) for c in e)+bytes(range(36,60))
        for p,c in ACTIONS:
            im=bytes(c[raw[j]]-24 for j in p[24:36])
            if im in images:assert images[im]==i
            images[im]=i
        assert ''.join(format(x,'x') for x in min(k for k,v in images.items() if v==i))==e
    text=''.join(' '.join(str(j-24) for j in m[24:36])+'\n' for m in moves)
    text+=str(len(images))+'\n'+''.join(str(i)+' '+' '.join(map(str,e))+'\n' for e,i in sorted(images.items()))
    exe=out/'panel-generator'
    subprocess.run(['c++','-O3','-std=c++17',str(HERE/'edge_panel.cpp'),'-o',str(exe)],check=True)
    p=subprocess.run([str(exe)],input=text,text=True,capture_output=True,check=True)
    print(p.stderr.strip())
    targets={};records=[]
    for line in p.stdout.splitlines():
        i,w=line.split();i=int(i);s=play(solved,[int(c,16) for c in w])
        assert images[bytes(v-24 for v in s[24:36])]==i
        k=sha(s);assert k not in targets;targets[k]=s
        records.append(dict(id=k,edge_class=EDGES[i],scramble=w,state=s.hex()))
    assert len(records)==12
    # Compare full states with the frozen indexed and panel inventories.
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    counts={};keys={canonical(s):k for k,s in targets.items()}
    assert len(keys)==len(targets)
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        from model import corner_tree
        # Edge filtering avoids constructing irrelevant corner states.
        cs=None;n=0
        for l in f.read_text().splitlines():
            r,j,_=l.split();b=bytes.fromhex(rows[int(r)][0])
            if bytes(v-24 for v in b[:12]) not in images:continue
            if cs is None:cs=sorted(corner_tree())
            s=cs[int(j)]+b
            if canonical(s) in keys:n+=1
        if n:counts[f.name]=n
    for f in (ROOT/'lower/h200/results/global-gaps-answers.tsv',ROOT/'lower/h200/results/global-gaps-derived.tsv'):
        n=0
        for l in f.read_text().splitlines():
            s=bytes.fromhex(l.split()[0])
            if bytes(v-24 for v in s[24:36]) in images and canonical(s) in keys:n+=1
        if n:counts[f.name]=n
    complete=set()
    for f in [TOP/'residual23/local-bundle-manifest.json',* (TOP/'body_pilot').glob('**/bundle/manifest.json')]:
        for r in json.loads(f.read_text()).values():complete.add(body_actions(bytes.fromhex(r['body']))[0])
    body_hits=sum(body_actions(s[24:])[0] in complete for s in targets.values())
    (out/'panel.json').write_text(json.dumps(dict(seed=20270101,walk_lengths='30–50',
        records=records,indexed_or_global_matches=counts,complete_body_matches=body_hits,
        scope='Legal scramble-conditioned sample, not uniform. Checks pinned indexed and global answer inventories and full-family body manifests.'),indent=2)+'\n')
    (out/'targets.tsv').write_text(''.join(r['id']+'\t'+r['state']+'\n' for r in records))
    exe.unlink()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);main(p.parse_args().output.resolve())
