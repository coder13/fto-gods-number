"""Reconcile the independently supplied paired-corner witnesses with live files."""
import argparse,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE/'residual23'),str(HERE/'body_pilot'),str(HERE),str(ROOT/'lower/h200')]
from model import frames,play,corner_tree
from extend23 import check
from finalize import canonical,body_actions
from extend_gaps import transform
from neighbor_seeds import ACTIONS
from wave_neighbor_cover import bundles
from universal_corners import word,fmt

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    p.add_argument('--joint',action='store_true');a=p.parse_args()
    source=HERE/('paired-corner/joint-verified.json' if a.joint else 'paired-corner/verified.json')
    outname='joint_corner_hits.tsv' if a.joint else 'paired_corner_hits.tsv'
    records=json.loads(source.read_text())
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=sorted(corner_tree()); states={}; words={}
    for rec in records:
        r,i=map(int,rec['key'].split(':'));s=corners[i]+bytes.fromhex(rows[r][0]);w=word(rec['word'])
        full_lex=min(transform(s,p,c) for p,c in ACTIONS)
        assert sha(full_lex)==rec['canonical_sha256'] and len(w)==rec['length']<=23
        assert frames.index(check(s,w))==rec['goal']
        states[rec['key']]=s;words[rec['key']]=w
    keys={canonical(s):k for k,s in states.items()}
    assert len(keys)==len(states)
    wanted={body_actions(s[24:])[0] for s in states.values()}
    rowids={i for i,r in enumerate(rows) if body_actions(bytes.fromhex(r[0]))[0] in wanted}
    overlaps={}
    def mark(k,source):
        if k:overlaps.setdefault(k,set()).add(source)
    files=[HERE/'wave_direct.tsv',HERE/'wave_gaps.tsv',HERE/'extend_gaps.tsv']
    files += [f for f in HERE.glob('*_hits.tsv') if f.name!=outname]
    for f in files:
        for l in f.read_text().splitlines():
            r,i,w=l.split()
            if int(r) in rowids:
                s=corners[int(i)]+bytes.fromhex(rows[int(r)][0])
                mark(keys.get(canonical(s)),f.name)
    for l in (HERE/'repair_words.tsv').read_text().splitlines():
        raw,w=l.split();s=bytes.fromhex(raw)
        if body_actions(s[24:])[0] in wanted:mark(keys.get(canonical(s)),'repair_words.tsv')
    complete=set()
    for folder in bundles(None):
        for rec in json.loads((folder/'manifest.json').read_text()).values():
            b=bytes.fromhex(rec['body'])
            if body_actions(b)[0] in wanted:complete.add(body_actions(b)[0])
    for name in ('ring','gaps','inverse','refresh','return'):
        f=ROOT/f'lower/h200/results/global-{name}-completed.tsv'
        for l in f.read_text().splitlines():
            b=bytes.fromhex(l.split()[0]);k=body_actions(b)[0]
            if k in wanted:complete.add(k)
    for k,s in states.items():
        if body_actions(s[24:])[0] in complete:mark(k,'named completed body')
    fresh=sorted(set(states)-set(overlaps))
    a.output.mkdir(parents=True,exist_ok=False)
    report=dict(input_sha256=sha(source.read_bytes()),
        candidates=len(states),distinct=len(keys),fresh_vs_named=fresh,
        overlaps={k:sorted(v) for k,v in overlaps.items()},
        scope='Current named indexed hit, repair and completed-body files, including all locally enumerated body bundles. Other historical partial inventories are not fully reconciled.')
    (a.output/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    (a.output/outname).write_text(''.join(
        f'{k.replace(":",chr(9))}\t{fmt(words[k])}\n' for k in fresh))
    text='''import Fto.Model
namespace Fto.Construct23.PairedReceipts
set_option maxHeartbeats 0
'''
    for i,k in enumerate(fresh):
        s=states[k];w=words[k];r=frames.index(play(s,w))
        nums=', '.join(map(str,w))
        text+=f'''
def target{i} : State := fun j => [{", ".join(map(str,s))}].getD j.val 0
theorem receipt{i} : within target{i} 23 := by
  refine ⟨[{nums}], by decide, ?_⟩
  refine ⟨{r}, ?_⟩
  have h : ∀ j : Site, run target{i} [{nums}] j =
      solved (Fin.ofNat 60 (readSite (frameRow {r}) j)) := by
    decide +kernel
  exact funext h
'''
    text+='\nend Fto.Construct23.PairedReceipts\n'
    if a.joint:text=text.replace('PairedReceipts','JointReceipts')
    (a.output/'PairedReceipts.lean').write_text(text)
    print(json.dumps(report))
if __name__=='__main__':main()
