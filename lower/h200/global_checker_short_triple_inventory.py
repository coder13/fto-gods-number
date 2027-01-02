"""Exact charged short-triple extension of the pinned 15-source B inventory.

The candidate grammar is source · (A B A or B A B short triple) · B,
followed by the common five-turn access. Only triples preserving the
selected-side readings can enter this fixed decoded slice.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import argparse
import json
import re
import struct
import subprocess
import tempfile
from itertools import product
from collections import defaultdict

from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from model import identity,moves,solved,step,play,undo

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
LEAN=REPO/'upper/construct23/ProjectedPalette.lean'
DATA=REPO/'lean/Fto/Data.lean'


def inputs():
    text=LEAN.read_text()
    block=text.split('#[',1)[1].split('] :',1)[0]+']'
    entrances=[tuple(map(int, re.findall(r'\d+',s)))
               for s in re.findall(r'\[([^\[\]]*)\]',block)]
    assert len(entrances)==15 and list(map(len,entrances))==[0]+[5]*14
    row=re.search(r'\| 3 => (0x[0-9a-f]+)',DATA.read_text().split('def frameRow')[1])
    frame=solved[::1]
    perm=int(row[1],16).to_bytes(60,'little')
    frame=step(solved,perm)
    sources=[play(frame,w) for w in entrances]
    assert all(bytes(s[i] for i in S[0])==bytes(frame[i] for i in S[0]) for s in sources)
    return frame,entrances,sources


def ball(board,depth):
    out={identity:()}
    queue=[identity]
    for p in queue:
        w=out[p]
        if len(w)==depth:continue
        for f in board:
            for m in (f,f+8):
                q=step(p,moves[m])
                if q not in out:out[q]=w+(m,);queue.append(q)
    return out


def bank(td,frame):
    balls=[ball(s,4) for s in (A,B)]
    assert all(Counter(map(len,b.values()))=={0:1,1:8,2:48,3:288,4:1728} for b in balls)
    data=td/'input'; out=td/'actions'; exe=td/'enumerate'
    with data.open('wb') as f:
        f.write(frame)
        for b in balls:
            f.write(struct.pack('<I',len(b)))
            for p,w in b.items():f.write(bytes([len(w)])+bytes(w)+p)
    subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_short_triple_inventory.cpp'),
                    '-o',str(exe)],check=True,timeout=30)
    result=subprocess.run([str(exe),str(data),str(out)],capture_output=True,text=True,
                          check=True,timeout=60)
    raw=out.read_bytes()
    assert len(raw)%68==0
    actions=[]
    for k in range(0,len(raw),68):
        p=raw[k:k+60];n=raw[k+60];w=tuple(raw[k+61:k+61+n])
        assert 3<=n<=7
        actions.append((p,w))
    return actions,result.stderr.strip()


def independent_guard_bank(frame):
    """Join prefix colors to inverse final-action colors, independently of C++."""
    balls=[ball(s,4) for s in (A,B)]
    sites=S[0];out={};raw=0
    for side in (0,1):
        suffix=defaultdict(list)
        for p,w in balls[side].items():
            if w:
                inv=bytes(p.index(i) for i in range(60))
                suffix[bytes(frame[inv[i]] for i in sites)].append((p,w))
        for a,u in balls[side].items():
            if not u:continue
            for b,v in balls[1-side].items():
                if not 0<len(v)<=2:continue
                ab=step(a,b)
                pat=bytes(frame[ab[i]] for i in sites)
                for c,w in suffix.get(pat,()):
                    if len(u)+len(w)>5:continue
                    raw+=1
                    p=step(ab,c);word=u+v+w
                    if p not in out or (len(word),word)<(len(out[p]),out[p]):
                        out[p]=word
    return out,raw


def check_encoding(frame):
    # Read the actual paired selector used by ProjectedTarget.encode.
    sym=(REPO/'lean/Fto/Symmetry.lean').read_text()
    parts=sym.split('private def rotations :')[1].split('private def relabelings :')
    def rows(text):
        return [tuple(int(x,16).to_bytes(60,'little') for x in pair)
                for pair in re.findall(r'⟨(0x[0-9a-f]+),\s*(0x[0-9a-f]+)',text)]
    rs,cs=rows(parts[0]),rows(parts[1].split('def next')[0])
    assert len(rs)==12 and len(cs)==48
    pos=step(cs[37][0],rs[11][0]);col=cs[37][1]
    from model import group_actions
    assert (pos,col) in group_actions()
    head=(13,9,13,9,10)
    pull=play(identity,undo(head))
    assert {pull[pos[i]] for i in S[0]}==set(S[0])
    encoded=bytes(col[play(frame,undo(head))[pos[i]]] for i in range(60))
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    reps=[(r['side'],bytes.fromhex(o['representative'])) for r in plan['rows']
          for o in r['color_orbits']]
    side,palette=reps[12]
    assert side==0 and bytes(encoded[i] for i in S[0])==palette
    # Because the pullback permutes the 12 sites and col is injective,
    # equality with the slice-12 readings is equivalent to equality on S[0].


def main(preflight):
    start=perf_counter()
    frame,entrances,sources=inputs()
    with tempfile.TemporaryDirectory(prefix='fto-short-triple-') as td:
        actions,log=bank(Path(td),frame)
    oracle,raw=independent_guard_bank(frame)
    assert dict(actions)==oracle and raw==16
    assert len(actions)==8
    sites=S[0]
    assert sites==[45,46,47,48,49,50,54,55,56,57,58,59]
    assert all({p[i] for i in sites}==set(sites) for p in moves)
    assert all(bytes(step(frame,moves[m])[i] for i in sites)==bytes(frame[i] for i in sites)
               for f in B for m in (f,f+8))
    check_encoding(frame)
    reductions=[]
    for p,w in sorted(actions,key=lambda z:z[1]):
        assert play(identity,w)==p
        matches=[m for f in B for m in (f,f+8) if moves[m]==p]
        assert len(matches)==1
        reductions.append(dict(triple=''.join(format(m,'x') for m in w),
                               equal_B_turn=format(matches[0],'x')))
    # Separate the 15 whole B orbits by an invariant of the full state.
    lean=(REPO/'upper/construct23/ProjectedDouble.lean').read_text()
    block=lean.split('def pairSite')[1].split(']')[0]
    pairs=[tuple(map(int,p)) for p in re.findall(r'\((\d+),(\d+)\)',block)]
    assert len(pairs)==12
    assert all({(moves[m][i],moves[m][j]) for i,j in pairs}==set(pairs)
               for f in B for m in (f,f+8))
    signatures=[tuple(sorted((s[i],s[j]) for i,j in pairs)) for s in sources]
    assert len(set(signatures))==15
    end=End(B)
    assert max(end.depth)==11 and len(end.depth)==933120
    assert all(p[:24]==identity[:24] for p in end.trit)
    assert all(p[24:36]==identity[24:36] for p in end.core)
    assert len({p[24:36] for p in end.trit})==81
    for x in sources:
        assert len(set(x[24:36]))==12
        assert len({step(x,p)[:24] for p in end.core})==11520
    population=1019744590233600000
    hist=Counter(5+len(w)+d for w in entrances for d in end.depth)
    assert sum(hist.values())==15*933120==13996800 and max(hist)==21
    # For any accepted triple m, m is a B generator. If a B suffix v is
    # appended, d_B(source, source*m*v) <= 1 + |v|. The triple costs 3.
    # Hence the base family already has a strictly cheaper charged route.
    counts={str(k):sum(n for d,n in hist.items() if d<=k) for k in (21,23)}
    out=dict(raw_guarded_tuples=raw,distinct_guarded_actions=len(actions),
        reductions=reductions,source_count=len(sources),B_order=len(end.depth),
        B_diameter=max(end.depth),source_signature_count=len(set(signatures)),
        baseline_price_histogram=dict(sorted(hist.items())),
        baseline_distinct=counts,incremental_distinct={'21':0,'23':0},
        price_improvements={'21':0,'23':0},union_distinct=counts,
        slice_population=population,remaining={k:population-v for k,v in counts.items()},
        input_sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in
                      (LEAN,DATA,REPO/'lean/Fto/Symmetry.lean',
                       REPO/'upper/construct23/ProjectedDouble.lean',
                       ROOT/'results/global-checker-guard-selected-slices.json')},
        native_log=log,seconds=round(perf_counter()-start,3),
        scope='Decoded slice 12, 15 pinned sources, a guard-preserving short triple '
              'then any B suffix, with the common five-turn access charged. All '
              'accepted triples equal one B turn as full site permutations. '
              'The baseline already includes each full B orbit. This does not '
              'cover arbitrary words on both sides of the forced internal triple.')
    if not preflight:
        (ROOT/'results/global-checker-short-triple-inventory.json').write_text(
            json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--preflight',action='store_true')
    main(p.parse_args().preflight)
