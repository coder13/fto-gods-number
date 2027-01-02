"""Costed fixed-center alignment veto and a bounded physical control.

The existing 6+5 / 6+6 center-return inventories count normalized half-pairs
with multiplicity across all solved frames. No claim is made about paths
that do not use a specified alignment first.
"""
import argparse, json, random, time
from hashlib import sha256
from pathlib import Path
from model import allow, moves, solved, play, undo, step, rotations, frames, identity
from extend23 import check, rename

HERE=Path(__file__).resolve().parent
FIBER=11520*239500800

def sample_alignment():
    # Independent deterministic development control, not the reserved benchmark.
    rng=random.Random(202701011520)
    w=[]
    while len(w)<12:
        choices=[m for m in range(16) if not w or allow[16*w[-1]+m]]
        w.append(rng.choice(choices))
    q=play(solved,undo(w))[36:]
    assert q!=solved[36:]
    assert play(play(solved,w),undo(w))[36:]==solved[36:]
    return w,q

def edge_returns(limit):
    # Existing replayable edge-only loops give a positive transfer control.
    raw=(HERE/'edge_kernel_short.json').read_bytes()
    rows=json.loads(raw)
    found={}
    for r in rows:
        w=tuple(int(c,16) for c in r['scramble'])
        if len(w)>limit:continue
        x=play(solved,w)
        assert x[:24]==solved[:24] and x[36:]==solved[36:]
        assert list(x[24:36])==r['edges']
        if x!=solved:
            assert x not in found
            found[x]=w
    return found,sha256(raw).hexdigest()

def center_pairs_to_sample(w):
    # Reuse the normalized half-pair counter with the sampled named colours
    # as the target. A nonzero count is not an exact distance.
    import subprocess,tempfile
    from global_checker_center_return import inputs,SITES
    from family_wave_mixed_incidence_verify import AS,BS
    data,frames=inputs(6,5)
    tokens=data.split()
    x=play(solved,undo(w))
    palettes=[sorted({solved[i] for i in side}) for side in (AS,BS)]
    code=sum(palettes[j//12].index(x[i])<<(2*j) for j,i in enumerate(SITES))
    assert int(tokens[-14])==len(frames)==12
    tokens[-13]=str(code)
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/'count'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'global_checker_fixed_center_witness.cpp'),'-o',str(exe)],check=True)
        out=subprocess.check_output([exe],input=' '.join(tokens),text=True)
    lines=out.splitlines()
    rows=[list(map(int,line.split())) for line in lines if not line.startswith('P ')]
    assert [r[0] for r in rows]==list(range(12))
    def unpack(w,n):return [(w>>(4*i))&15 for i in range(n)]
    witnesses=[]
    for row in rows:
        frame,count,d,l,dl,r,dr=row[:7]
        assert sum(row[7:])==count
        if count:
            path=unpack(l,dl)+undo(unpack(r,dr))
            assert len(path)==d and play(x,path)[36:]==__import__('model').frames[frame][36:]
            witnesses.append((d,frame,path))
    paths=[]
    for line in lines:
        if not line.startswith('P '):continue
        _,f,l,dl,r,dr=line.split()
        f,l,dl,r,dr=map(int,(f,l,dl,r,dr))
        path=unpack(l,dl)+undo(unpack(r,dr))
        assert play(x,path)[36:]==__import__('model').frames[f][36:]
        paths.append((f,path))
    assert len(paths)==sum(r[1] for r in rows)
    best=min(witnesses) if witnesses else None
    return (sum(r[1] for r in rows),best,[r[1] for r in rows],witnesses,
            [sum(r[7+d] for r in rows) for d in range(12)],paths)

# Explicit alignments from the bounded 6+5 centre projection join. Each
# sends the same named centre pair to the indicated solved frame.
ALIGNMENTS = (
    '2895a14efc','c9c34f9fde','2b9650f2c98','8e412f5610',
    '103fcdfd34','3847501a698','ea35fb75c','0af5fe283',
    'c83416738da','e4a903e186','b8bc589834','516d843482')

def rotation_checks():
    # Trace-normal words are canonical for commuting opposite-face blocks.
    # A rotation permutes the four opposite pairs; sorting each block gives
    # a length-preserving bijection of normal words.
    opp=(7,6,3,2,5,4,1,0)
    for i in range(8):
        for j in range(i+1,8):
            assert (step(moves[i],moves[j])==step(moves[j],moves[i])) == (opp[i]==j)
    for r in rotations:
        ri=bytes(r.index(i) for i in range(60))
        perm=[moves.index(step(ri,step(m,r))) for m in moves]
        assert sorted(perm)==list(range(16))
        assert all(perm[i^8]==(perm[i]^8) for i in range(16))
        assert all(perm[opp[i]]%8==opp[perm[i]%8] for i in range(8))

def main(recount):
    from collections import Counter
    start=time.monotonic()
    w,q=sample_alignment()
    original=undo(w)
    assert play(play(solved,original),w)==solved
    assert check(play(solved,original),w,12)==solved
    inventory={}
    for r,name in ((11,'center-return-obstruction.json'),(12,'center-return-12-obstruction.json')):
        raw=(HERE/'results/family-wave'/name).read_bytes()
        data=json.loads(raw)
        assert data['center_site_kernel_lower']==FIBER
        assert data['matching_pairs_upper']==sum(data['pairs_by_frame'])
        inventory[r]=(data['matching_pairs_upper'],sha256(raw).hexdigest())
        if r==12:
            norm2=data['pairs_by_frame'][0]
    rotation_checks()
    if recount:
        sample_pairs,better,by_frame,witnesses,by_depth,paths=center_pairs_to_sample(w)
        (HERE/'results/global-checker-center-alignment-paths.json').write_text(
            json.dumps([dict(frame=f,word=''.join(format(m,'x') for m in p))
                        for f,p in paths],indent=2)+'\n')
    else:
        paths=[(r['frame'],[int(c,16) for c in r['word']]) for r in json.loads(
            (HERE/'results/global-checker-center-alignment-paths.json').read_text())]
        sample_pairs=len(paths);better=None;by_frame=None;witnesses=[]
        by_depth=[sum(len(p)==d for _,p in paths) for d in range(12)]
    if recount:
        assert {f:''.join(format(m,'x') for m in p) for d,f,p in witnesses}==dict(enumerate(ALIGNMENTS))
    # Length 13 = 6+1+6 and length 14 = 6+2+6. For a fixed
    # middle, Cauchy–Schwarz bounds matching projected halves by norm2.
    # Rotation preserves the norm of the length <=6 word histogram.
    cap14=inventory[12][0]+12*(16+16**2)*norm2
    caps={11:inventory[11][0],12:inventory[12][0],
          13:inventory[12][0]+12*16*norm2,14:cap14}
    bounds=[]
    for d in (9,10,11,12):
        cap=caps[23-d]
        bounds.append(dict(min_alignment_cost=d,remaining_upper=23-d,
            per_alignment_upper=cap,
            alignments_for_10pct=(FIBER+10*cap-1)//(10*cap),
            alignments_for_50pct=(FIBER+2*cap-1)//(2*cap),
            alignments_for_full=(FIBER+cap-1)//cap))
    weighted=sum(n*caps[23-d] for d,n in enumerate(by_depth) if n)
    assert weighted==188556749334 and weighted<FIBER
    # Transfer the same edge-only bank through each solved-frame alignment.
    # A different alignment may give the same target; dedup full 60-byte states.
    raw=(HERE/'edge_kernel_short.json').read_bytes()
    bank=[()] + [tuple(int(c,16) for c in r['scramble']) for r in json.loads(raw)]
    for v in bank:
        x=play(solved,v)
        assert len(v)<=12 and x[:24]==solved[:24] and x[36:]==solved[36:]
    # Deduplicate the 246 half-pair alignments by full labelled action and
    # destination frame, keeping the cheapest witnessed representative.
    align={}
    for f,u in paths:
        assert len(u)<=11
        assert play(play(solved,original),u)[36:]==frames[f][36:]
        action=play(identity,u)
        key=(f,action)
        if key not in align or len(u)<len(align[key]):align[key]=u
    mids=[]
    for f in range(12):
        row=[]
        for v in bank:
            rv=rename(rotations[f],v)
            mid=play(frames[f],rv)
            assert mid==step(play(solved,v),rotations[f])
            row.append((mid,undo(rv),len(v)))
        mids.append(row)
    seen={};dual=0;products=0;per_alignment=[]
    for (f,_),u in align.items():
        back=play(identity,undo(u))
        local=set()
        for mid,tail,cost in mids[f]:
            x=step(mid,back);n=len(u)+cost;products+=1
            assert x[36:]==q and n<=23
            if products%997==0 or cost==0:
                sol=list(u)+tail
                assert play(x,sol)==frames[f] and check(x,sol,23)==frames[f]
                dual+=1
            local.add(x)
            if n<seen.get(x,99):seen[x]=n
        per_alignment.append(len(local))
    assert all(n==len(bank) for n in per_alignment)
    assert len(seen)<=weighted
    from collections import Counter
    print(json.dumps(dict(scope='One named center pair; prescribed center-first alignments and transferred edge loops.',
        initial_scramble=''.join(format(m,'x') for m in original),centers=q.hex(),
        fiber_size=FIBER,return_inventories={str(k):dict(pairs=v[0],sha256=v[1])
            for k,v in inventory.items()},norm6_squared=norm2,return_upper=caps,
        center_sample_pairs_le11=sample_pairs,center_sample_pairs_by_frame=by_frame,center_sample_pairs_by_depth=by_depth,
        best_alignment_within_11=None if better is None else dict(turns=better[0],frame=better[1],
            word=''.join(format(m,'x') for m in better[2])),
        alignments_by_frame=list(ALIGNMENTS),bounds=bounds,
        all_short_alignment_upper=weighted,all_short_alignment_fraction=weighted/FIBER,
        short_alignment_complement_lower=FIBER-weighted,
        edge_bank_sha256=sha256(raw).hexdigest(),bank_size=len(bank),
        distinct_alignment_actions=len(align),transferred_products=products,
        distinct_union=len(seen),duplicate_products=products-len(seen),
        witnessed_cost_histogram=dict(sorted(Counter(seen.values()).items())),
        native_certified_products=products,dual_replayed_products=dual,
        seconds=round(time.monotonic()-start,3)),indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--recount',action='store_true',help='repeat the bounded 6+5 center join')
    main(p.parse_args().recount)
