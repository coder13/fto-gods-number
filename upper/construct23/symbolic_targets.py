"""Target-owned test of the ordered product k then u, |k|≤18, |u|≤5.

Uses the frozen wave-209 candidate residuals, excluding its already completed
candidate. No inference of global novelty or impossibility is made.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(ROOT/'lower/h200')]
from model import solved, identity, moves, step, play, undo, allow, corner_tree, frames
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check
from universal_corners import word, fmt

def digest(data): return hashlib.sha256(data).hexdigest()
def body_image(b,p,c): return bytes(c[b[j-24]] for j in p[24:])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args()
    start=time.monotonic()
    panel=HERE/'body_pilot/neighbor-wave209'
    screen=json.loads((panel/'screen.json').read_text())
    known=json.loads((panel/'known.json').read_text())
    corners=sorted(corner_tree())
    # Candidate 0 was fully certified in the frozen wave.
    targets={}
    for record in known:
        n=record['candidate']
        if n==0: continue
        b=bytes.fromhex(screen['reports'][n]['body'])
        for j in record['indices']:
            targets[n,j]=corners[j]+b
    # Baseline is the original two-local-loop bank. Expanded bank contains it.
    local=[word(s) for s in (HERE/'corner-loops/loops.tsv').read_text().splitlines()]
    base=[()]+local+[u+v for u in local for v in local]
    bank={}
    for w in base:
        s=play(solved,w)
        assert s[24:]==solved[24:] and len(w)<=18
        if s not in bank or (len(w),w)<(len(bank[s]),bank[s]): bank[s]=w
    baseline=set(bank)
    for line in (HERE/'universal-corners/actions.tsv').read_text().splitlines():
        _,_,raw=line.split('\t'); w=word(raw)
        if len(w)>18: continue
        s=play(solved,w)
        assert s[24:]==solved[24:]
        if s not in bank or (len(w),w)<(len(bank[s]),bank[s]): bank[s]=w
    # Transform each target body into each symmetry image. Enumerate short u
    # once and retain only images requested by this frozen target set.
    bybody=defaultdict(list)
    bodies={s[24:] for s in targets.values()}
    stabilizer=ACTIONS
    for b in bodies:
        for idx,(p,c) in enumerate(stabilizer):
            bybody[body_image(b,p,c)].append((b,idx))
    targets_by_body=defaultdict(list)
    for key,s in targets.items(): targets_by_body[s[24:]].append((key,s))
    # A symmetry's move transport is verified on a nontrivial state.
    renames=[]
    for p,c in stabilizer:
        assert {transform(f,p,c) for f in frames} == set(frames)
        inv=bytes(p.index(i) for i in identity)
        rename=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        invrename=tuple(rename.index(i) for i in range(16))
        for m in range(16):
            assert step(moves[m],p)==step(p,moves[rename[m]])
        renames.append(invrename)
    control_checks=0
    k=next(w for w in bank.values() if len(w)==18)
    u=(0,1,2,3,4)
    planted=play(play(solved,k),u)
    assert bank[play(planted,undo(u))]==k
    for idx,(p,c) in enumerate(stabilizer):
        t=transform(planted,p,c)
        rename=renames[idx]
        # Transport a known solution back from the transformed state.
        forward=tuple(rename.index(i) for i in range(16))
        v=tuple(forward[m] for m in tuple(undo(u))+tuple(undo(k)))
        assert play(t,v)==transform(solved,p,c)
        back=tuple(rename[m] for m in v)
        assert play(planted,back)==solved
        control_checks+=1
    prep=time.monotonic()-start
    found={}; base_found=set(); joins=0; words_seen=0
    def visit(s,u):
        nonlocal joins,words_seen
        words_seen+=1
        for b,idx in bybody.get(s[24:],()):
            p,c=stabilizer[idx]
            for key,original in targets_by_body[b]:
                joins+=1
                t=transform(original,p,c)
                reduced=play(t,undo(u))
                k=bank.get(reduced)
                if k is None: continue
                if reduced in baseline: base_found.add(key)
                v=tuple(renames[idx][m] for m in tuple(undo(u))+tuple(undo(k)))
                assert len(v)<=23
                old=found.get(key)
                if old is None or (len(v),v)<(len(old[0]),old[0]):
                    found[key]=(v,u,k,idx)
        if len(u)==5:return
        for m in range(16):
            if not u or allow[u[-1]*16+m]:
                visit(step(s,moves[m]),u+(m,))
    visit(solved,())
    search=time.monotonic()-start-prep
    for key,(v,u,k,idx) in found.items(): check(targets[key],v)
    verify=time.monotonic()-start-prep-search
    a.output.mkdir(parents=True,exist_ok=False)
    with (a.output/'targets.tsv').open('w') as f:
        for (n,j),s in sorted(targets.items()):
            f.write(f'{n}:{j}\t{s.hex()}\n')
    with (a.output/'solutions.tsv').open('w') as f:
        for (n,j),(v,u,k,idx) in sorted(found.items()):
            f.write(f'{n}:{j}\t{fmt(v)}\t{fmt(u)}\t{fmt(k)}\t{idx}\n')
    residual=sorted(set(targets)-set(found))
    (a.output/'residual.tsv').write_text(''.join(f'{n}:{j}\t{targets[n,j].hex()}\n' for n,j in residual))
    report=dict(symmetries=len(stabilizer),planted_controls=control_checks,input_hashes={str(f.relative_to(HERE)):digest(f.read_bytes()) for f in
        (panel/'screen.json',panel/'known.json',HERE/'universal-corners/actions.tsv')},
        targets=len(targets),bodies=len(bodies),bank_states=len(bank),baseline_bank=len(baseline),
        normalized_body_words=words_seen,body_joins=joins,baseline_hits=len(base_found),
        expanded_hits=len(found),additional=len(set(found)-base_found),residual=len(residual),
        costs_seconds=dict(preparation=round(prep,3),search=round(search,3),replay=round(verify,3)),
        scope='Frozen wave-209 known residuals excluding completed candidate 0; symmetries and normalized u≤5. Positive full-state witnesses only. Other historical partial inventories are not reconciled.')
    (a.output/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
if __name__=='__main__':main()
