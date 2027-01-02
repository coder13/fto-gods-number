"""Exact one-body union for nonempty pinned corner corrections at budget 21."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from global_checker_body_corner_gate import (
    HERE, BANK, BANK_HASH, TARGET, half_input, corner_tree, frames, identity,
    moves, play, rotations, solved, step, undo, rename, check, halves,
)


def main():
    start=perf_counter()
    label,ident,h,word=TARGET.read_text().split()
    target=bytes.fromhex(h)
    known=tuple(int(c,16) for c in word)
    assert play(target,known) in frames and check(target,known,21) in frames
    corners=set(corner_tree())
    assert len(corners)==11520 and target[:24] in corners
    raw=BANK.read_bytes();assert sha256(raw).hexdigest()==BANK_HASH
    bank={bytes.fromhex(c):tuple(int(m,16) for m in w)
          for c,w in json.loads(gzip.decompress(raw))['solutions'].items()}
    assert len(bank)==11520 and min(len(w) for w in bank.values() if w)==9
    # The previous gate validated every bank word and its rotated image.
    setup=perf_counter()
    control=play(target,(1,10,3,4,2,12,8,7,11,0,6,13))
    data=half_input(target,6)+' '+' '.join(map(str,control[24:]))
    with tempfile.TemporaryDirectory(prefix='fto-corner-12-') as td:
        exe=Path(td)/'join'
        subprocess.run(['c++','-O3','-std=c++17',
                        str(HERE/'global_checker_body_corner_12.cpp'),'-o',str(exe)],
                       check=True,timeout=30)
        # Compare the packed implementation with the earlier literal-byte
        # join at radius five, on both the target and a planted positive.
        old=Path(td)/'old'
        subprocess.run(['c++','-O3','-std=c++17',
                        str(HERE/'global_checker_body_corner_gate.cpp'),'-o',str(old)],
                       check=True,timeout=30)
        for test in (target,play(target,(1,10,3,4,2,12,8,7,11,0))):
            ctrl=play(test,(1,10,3,4,2,12))
            packed=subprocess.run([exe],input=half_input(test,5)+' '+
                ' '.join(map(str,ctrl[24:])),text=True,capture_output=True,
                check=True,timeout=30)
            got=Counter(tuple(map(int,l.split())) for l in packed.stdout.splitlines()
                        if int(l.split()[0])<12)
            ref,_=halves(old,test,5)
            # The old join stores the inverse right word; compare physical
            # endpoint and price, retaining multiplicity.
            def unpack(w,n):return tuple((w>>(4*i))&15 for i in range(n))
            actual=Counter()
            for (f,dl,l,dr,r),n in got.items():
                w=unpack(l,dl)+tuple(undo(unpack(r,dr)))
                actual[f,play(test,w),len(w)]+=n
            expected=Counter((f,play(test,w),len(w)) for f,w in ref)
            assert actual==expected
        proc=subprocess.run([exe],input=data,text=True,capture_output=True,
                            check=True,timeout=60)
    def unpack(w,n):return tuple((w>>(4*i))&15 for i in range(n))
    align={};controls=0;raw_count=Counter()
    for line in proc.stdout.splitlines():
        f,dl,l,dr,r=map(int,line.split())
        w=unpack(l,dl)+tuple(undo(unpack(r,dr)))
        if f==12:
            assert play(target,w)[24:]==control[24:]
            controls+=1
            continue
        assert 0<=f<12 and len(w)<=12 and play(target,w)[24:]==frames[f][24:]
        raw_count[len(w)]+=1
        p=play(identity,w)[:24];k=(f,p)
        if k not in align or (len(w),w)<(len(align[k]),align[k]):align[k]=w
    assert controls>0
    join=perf_counter()
    # Transport the certified corner-only table to each physical goal.
    rotated=[]
    for f,rot in enumerate(rotations):
        ren=[rename(rot,[m])[0] for m in range(16)]
        row=[]
        for c,v in bank.items():
            y=step(c+solved[24:],rot)
            if len(v)>21:continue
            row.append((y[:24],tuple(ren[m] for m in v)))
        rotated.append(row)
    winners={};products=0
    for (f,p),u in align.items():
        for final,v in rotated[f]:
            if len(u)+len(v)>21:continue
            c=bytearray(24)
            for i,j in enumerate(p):c[j]=final[i]
            c=bytes(c)
            if c not in corners:continue
            products+=1
            w=u+v
            if c not in winners or (len(w),w)<(len(winners[c][1]),winners[c][1]):
                winners[c]=(f,w)
    rows=[]
    for i,(c,(f,w)) in enumerate(sorted(winners.items())):
        x=c+target[24:]
        assert play(x,w)==frames[f] and len(w)<=21
        if i%max(1,len(winners)//32)==0:assert check(x,w,21)==frames[f]
        rows.append(f'{c.hex()}\t{f}\t{"".join(format(m,"x") for m in w)}\n')
    out=HERE/'results/global-checker-body-corner-12-witnesses.tsv.gz'
    with gzip.GzipFile(filename=str(out),mode='wb',mtime=0) as z:z.write(''.join(rows).encode())
    costs=Counter(map(len,bank.values()))
    capacity={}
    if not raw_count:
        for k in (21,23):
            per=sum(n for c,n in costs.items() if c<=k-13)
            capacity[k]=dict(max_corners_per_alignment=per,
                minimum_alignments=(len(corners)+per-1)//per)
    # Only symmetries fixing the full body can transfer a witness within
    # this fiber. Check the physical move and goal transport first.
    from model import group_actions
    group=group_actions()
    stabilizers=[]
    for p,c in group:
        assert sorted(p[:24])==list(range(24))
        pi=bytes(p.index(i) for i in range(60))
        turns=[moves.index(step(pi,step(m,p))) for m in moves]
        image=lambda s:bytes(c[s[p[i]]] for i in range(60))
        assert all(image(f) in frames for f in frames)
        assert all(image(step(target,moves[m]))==step(image(target),moves[turns[m]])
                   for m in range(16))
        if image(target)[24:]==target[24:]:
            stabilizers.append((p,c,turns))
    assert stabilizers
    corner_images=lambda x:{bytes(c[x[p[i]]] for i in range(24))
                            for p,c,_ in stabilizers}
    orbits={frozenset(corner_images(x+target[24:])) for x in corners}
    assert set().union(*orbits)==corners
    receipt_images=set()
    for p,c,turns in stabilizers:
        y=bytes(c[target[p[i]]] for i in range(60))
        assert y[24:]==target[24:] and y[:24] in corners
        assert play(y,[turns[m] for m in known])==bytes(
            c[play(target,known)[p[i]]] for i in range(60))
        receipt_images.add(y[:24])
    result=dict(scope='One B04 body, all 11520 corners. All <=12 body alignments '
        'then pinned corner-only bank at additive budget 21. Includes direct <=12. '
        'Direct 13..21 solutions and other routes are not counted.',
        target_label=label,target_id=ident,target_sha256=sha256(TARGET.read_bytes()).hexdigest(),
        bank_sha256=BANK_HASH,half_depth=6,control_matches=controls,
        packed_transition_bit_controls=1920,depth5_independent_crosscheck=True,
        native_join=proc.stderr.strip(),alignment_pairs_by_length=dict(sorted(raw_count.items())),
        distinct_alignment_actions_by_goal=len(align),accepted_products=products,
        necessary_full_fiber_capacity=capacity,
        body_stabilizer_order=len(stabilizers),
        corner_orbit_size_histogram=dict(sorted(Counter(map(len,orbits)).items())),
        known_21_receipt_images_in_fiber=len(receipt_images),
        covered=len(winners),uncovered=11520-len(winners),
        witnessed_costs=dict(sorted(Counter(len(w) for f,w in winners.values()).items())),
        known_target_in_union=target[:24] in winners,
        setup_seconds=round(setup-start,3),join_seconds=round(join-setup,3),
        total_seconds=round(perf_counter()-start,3),
        witness_sha256=sha256(out.read_bytes()).hexdigest())
    (HERE/'results/global-checker-body-corner-12.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
