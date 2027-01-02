"""Screen two-turn entrances from a frozen union of certified full families.

Each offer carries the exact missing-corner set after an action-preserving
prefix rewrite. Intersecting these sets computes the union of offered coverage.
The screen is positive-only. Materialization replays both physical models.
"""
import argparse, gzip, hashlib, json, sys, time
from collections import Counter, defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree, identity, moves, step, play, frames
from neighbor_transfer import ball, body_image
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from finalize import body_actions
from two_entry_screen import replacement
from extend23 import check
from wave_neighbor_cover import bundles

def sha(b): return hashlib.sha256(b).hexdigest()

def load(stage):
    sources={}
    for folder in bundles(stage):
        for row, rec in json.loads((folder/'manifest.json').read_text()).items():
            raw=gzip.decompress((folder/f'{row}.txt.gz').read_bytes())
            assert sha(raw)==rec['ledger_sha256'] and row not in sources
            lines=raw.decode().splitlines()
            body=bytes.fromhex(rec['body'])
            assert lines[0]=='FTO1 '+body.hex() and len(lines)==11521
            words=[tuple(int(c,16) for c in w) if w!='-' else () for w in lines[1:]]
            assert all(len(w)<=23 for w in words)
            sources[row]=(body,words,rec['ledger_sha256'])
    assert len(sources)==stage
    return sources

def main(stage,out,limit,materialize,previous=None):
    tick=time.monotonic()
    sources=load(stage)
    excluded={body_actions(b)[0] for b,_,_ in sources.values()}
    for f in (ROOT/'lower/h200/results/global-return-completed.tsv',
              ROOT/'lower/h200/results/family-wave/seams-additional.txt'):
        excluded.update(body_actions(bytes.fromhex(l.split()[0]))[0] for l in f.read_text().splitlines())
    excluded.update(body_actions(bytes.fromhex(x['body']))[0] for x in json.loads((TOP/'residual23/local-bundle-manifest.json').read_text()).values())
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    paths=ball(4)
    pairs=[(a,b) for a in range(16) for b in range(16) if a%8!=b%8]
    # A new passing offer either originates in a newly added family or
    # already appeared in the previous screen. Recompute the union for all
    # such candidate bodies using every current source.
    eligible=None
    if previous is not None:
        old=json.loads(previous.read_text())
        assert old['limit']==limit and old['stage']<=stage
        assert all(r in sources and sources[r][2]==h for r,h in old['source_hashes'].items())
        eligible={bytes.fromhex(r['body']) for r in old['reports']}
        for row,(body,words,_) in sources.items():
            if row in old['source_hashes']:continue
            freq=Counter(w for w in words if len(w)>=22)
            order=sorted(freq,key=lambda w:(-len(w),w))
            for pair in pairs:
                n=0
                for w in order:
                    if replacement(paths,pair,w) is None:
                        n+=freq[w]
                        if n>limit:break
                if n<=limit:
                    moved=play(bytes(24)+body,pair)[24:]
                    eligible.add(min(body_image(moved,p,c) for p,c in ACTIONS))
    eligible_images=None
    if eligible is not None:
        eligible_images={body_image(b,p,c) for b in eligible for p,c in ACTIONS}
    offers=defaultdict(list);tested=passed=0
    for row,(body,words,_) in sources.items():
        freq=Counter(w for w in words if len(w)>=22)
        order=sorted(freq,key=lambda w:(-len(w),w))
        for pair in pairs:
            tested+=1
            images=None
            if eligible is not None:
                moved=play(bytes(24)+body,pair)[24:]
                if moved not in eligible_images:continue
                images=[body_image(moved,p,c) for p,c in ACTIONS]
                if min(images) not in eligible:continue
            bad=set();n=0
            for w in order:
                if replacement(paths,pair,w) is None:
                    bad.add(w);n+=freq[w]
                    if n>limit:break
            if n>limit:continue
            passed+=1
            moved=play(bytes(24)+body,pair)[24:]
            if images is None:images=[body_image(moved,p,c) for p,c in ACTIONS]
            key=min(images)
            if key in excluded:continue
            for act,(im,(p,c)) in enumerate(zip(images,ACTIONS)):
                if im!=key:continue
                missing=frozenset(ci[transform(play(corners[i]+body,pair),p,c)[:24]]
                    for i,w in enumerate(words) if w in bad)
                assert len(missing)==n
                offers[key].append((missing,row,pair,act))
    reports=[]
    for body,oo in offers.items():
        oo.sort(key=lambda v:(len(v[0]),v[1],v[2],v[3]))
        residual=set(range(11520));used=[]
        while True:
            o=min(oo,key=lambda x:len(residual&x[0]))
            nxt=residual&o[0]
            if len(nxt)==len(residual):break
            residual=nxt;used.append((o[1],o[2],o[3]))
            if not residual:break
        reports.append(dict(body=body.hex(),offers=len(oo),best_single_missing=len(oo[0][0]),
            union_missing=len(residual),sources=used,missing_indices=sorted(residual)))
    reports.sort(key=lambda r:(r['union_missing'],r['body']))
    result=dict(stage=stage,source_hashes={r:v[2] for r,v in sources.items()},limit=limit,
        tested_pairs=tested,passing_pairs=passed,candidates=len(reports),
        incremental_from=str(previous) if previous else None,
        complete_candidates=sum(r['union_missing']==0 for r in reports),
        reports=reports,seconds=round(time.monotonic()-tick,3),
        scope='Exact union of screened offers only. Missing means unknown, not distance >23.')
    out.mkdir(parents=True,exist_ok=False)
    (out/'screen.json').write_text(json.dumps(result,indent=2)+'\n')
    if materialize and reports:
        r=reports[0];target=bytes.fromhex(r['body']);found={}
        for row,pair,act in r['sources']:
            body,words,_=sources[row];p,c=ACTIONS[act]
            inv=bytes(p.index(j) for j in identity)
            rename=tuple(moves.index(step(inv,step(m,p))) for m in moves)
            back=tuple(m^8 for m in reversed(pair))
            for corner,w in zip(corners,words):
                sol=back+w if len(w)<=21 else replacement(paths,pair,w)
                if sol is None:continue
                s=transform(play(corner+body,pair),p,c)
                assert s[24:]==target
                i=ci[s[:24]]
                if i in found:continue
                v=tuple(rename[m] for m in sol)
                assert len(v)<=23 and play(s,v) in frames
                check(s,v);found[i]=v
        assert set(range(11520))-set(found)==set(r['missing_indices'])
        (out/'best-words.tsv').write_text(''.join(f"{i}\t{''.join(format(m,'x') for m in w) or '-'}\n" for i,w in sorted(found.items())))
    print({k:v for k,v in result.items() if k not in ('reports','source_hashes')})
    if reports:print('best',[(r['best_single_missing'],r['union_missing']) for r in reports[:5]])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--stage',type=int,default=56)
    p.add_argument('--limit',type=int,default=16);p.add_argument('--materialize',action='store_true')
    p.add_argument('--previous',type=Path)
    a=p.parse_args();assert a.limit>=0;main(a.stage,a.output.resolve(),a.limit,a.materialize,a.previous)
