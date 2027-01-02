"""Charge a corner-only correction after every frozen short center alignment.

Compare full states against the existing edge-loop transfer union for the same
named center fibre. No new corner search or global novelty is implied.
"""
from collections import Counter
import gzip, json, time
from hashlib import sha256
from pathlib import Path
from operator import itemgetter
from contextlib import redirect_stdout
from io import StringIO
from model import identity, solved, frames, rotations, play, step, undo
from extend23 import check, rename
from global_checker_fixed_center_alignment import sample_alignment, HERE

def main():
    start=time.monotonic()
    raw=(HERE/'results/global-checker-corner-lift-bank-v1.json.gz').read_bytes()
    assert sha256(raw).hexdigest()=='8510e1d90f360976b8a6c84762eccccc4958759f26fe4f27b259d1be0da01891'
    table={bytes.fromhex(k):tuple(int(m,16) for m in w)
           for k,w in json.loads(gzip.decompress(raw))['solutions'].items()}
    assert len(table)==11520
    for c,w in table.items():
        assert play(c+solved[24:],w)==solved
        assert play(identity,w)[24:36]==identity[24:36]
    paths=json.loads((HERE/'results/global-checker-center-alignment-paths.json').read_text())
    align={}
    for r in paths:
        f=r['frame'];u=tuple(int(m,16) for m in r['word'])
        key=(f,play(identity,u))
        if key not in align or len(u)<len(align[key]):align[key]=u
    _,q=sample_alignment()
    eb=json.loads((HERE/'edge_kernel_short.json').read_text())
    ew=[()] + [tuple(int(m,16) for m in r['scramble']) for r in eb]
    edge_mids={f:[play(frames[f],rename(rotations[f],w)) for w in ew] for f in range(12)}
    # Each rotated corner table is a lookup of actual states and charged words.
    corners={}
    for f in range(12):
        row=[]
        for c,w in sorted(table.items()):
            if len(w)>23:continue
            y=step(c+solved[24:],rotations[f]);v=tuple(rename(rotations[f],w))
            assert play(y,v)==frames[f]
            row.append((y,v))
        corners[f]=row
    old=set();new={};products=0;by_depth=Counter();samples=[]
    for (f,_),u in sorted(align.items()):
        inv_u=play(identity,undo(u))
        for y in edge_mids[f]:
            x=step(y,inv_u)
            assert x[36:]==q
            old.add(x)
        for y,v in corners[f]:
            n=len(u)+len(v)
            if n>23:continue
            x=step(y,inv_u);products+=1;by_depth[len(u)]+=1
            assert x[36:]==q
            if n<new.get(x,99):
                new[x]=n
                if len(samples)<32 and (products==1 or products%997==0):
                    w=u+v
                    assert play(x,w)==frames[f] and check(x,w,23)==frames[f]
                    samples.append(dict(state=x.hex(),solution=''.join(format(m,'x') for m in w)))
    assert len(old)==282406
    overlap=len(old.intersection(new));fresh=len(new)-overlap
    # Compare with the stronger shared-opening piece join at every frozen
    # alignment, charging the actual cheapest joined witness. Transform only
    # edges first; this is a filter, not a substitute for the full key.
    from global_checker_parallel_piece_join import main as piece_join
    with redirect_stdout(StringIO()):
        piece=piece_join()
    edge_keys={e for c,e in piece}
    projections=[]
    for (f,_),u in sorted(align.items()):
        rot=rotations[f];ri=bytes(rot.index(i) for i in range(60))
        p=step(play(identity,u),ri)
        projections.append((len(u),itemgetter(*p[24:36]),itemgetter(*p[:24])))
    piece_overlap=0
    for x in new:
        for n,edge_get,corner_get in projections:
            e=bytes(edge_get(x))
            if e not in edge_keys:continue
            c=bytes(corner_get(x));cost=piece.get((c,e))
            if cost is not None and n+cost<=23:
                piece_overlap+=1;break
    assert piece_overlap>=overlap
    from model import allow
    v=[1]*16;words=[1,16]
    for d in range(2,15):
        v=[sum(v[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
        words.append(sum(v))
    # Any arbitrary normalized u followed by a nonempty pinned corner tail.
    global_one=sum(sum(words[:24-len(w)]) for w in table.values() if 0<len(w)<=23)
    population=11520*239500800*369600**2
    assert global_one==82294660301802220
    print(json.dumps(dict(scope='One named center fibre; short frozen alignments plus '
        'corner-only table, compared to the same alignments plus edge bank.',
        corner_bank_sha256=sha256(raw).hexdigest(),corner_states=len(table),
        corner_costs=dict(sorted(Counter(map(len,table.values())).items())),
        distinct_alignments=len(align),products=products,products_by_alignment_cost=dict(sorted(by_depth.items())),
        edge_union=len(old),corner_union=len(new),overlap=overlap,additional=fresh,
        combined=len(old)+fresh,piece_bank_size=len(piece),
        corner_overlap_with_aligned_piece_union=piece_overlap,
        corner_additional_to_aligned_piece_union=len(new)-piece_overlap,
        global_corner_only_one_frame_upper=global_one,
        global_corner_only_all_frames_upper=12*global_one,
        global_corner_only_fraction_upper=12*global_one/population,
        dual_samples=samples,seconds=round(time.monotonic()-start,3)),indent=2))

if __name__=='__main__':main()
