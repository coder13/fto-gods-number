"""Target-owned 5+5 body alignment followed by a charged corner-only bank.

The selected body is fixed and all 11,520 corner choices are accounted for.
This is an exact union for this route grammar and pinned bank only.
"""
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from model import allow, corner_tree, frames, identity, moves, play, rotations, solved, step, undo
from extend23 import check, rename

HERE=Path(__file__).resolve().parent
BANK=HERE/'results/global-checker-corner-lift-bank-v1.json.gz'
BANK_HASH='8510e1d90f360976b8a6c84762eccccc4958759f26fe4f27b259d1be0da01891'
TARGET=HERE/'global-checker-body-corner-target.tsv'


def half_input(target, depth):
    assert len(target)==60 and len(frames)==12
    pulls=[[m[i]-24 for i in range(24,60)] for m in moves]
    assert all(sorted(p)==list(range(36)) for p in pulls)
    data=[depth]+[x for p in pulls for x in p]+list(allow)
    data+=list(target[24:])+[x for f in frames for x in f[24:]]
    return ' '.join(map(str,data))

def halves(exe, target, depth):
    p=subprocess.run([exe],input=half_input(target,depth),text=True,
                     capture_output=True,check=True,timeout=30)
    def unpack(w,n):return tuple((w>>(4*i))&15 for i in range(n))
    out=[]
    for line in p.stdout.splitlines():
        f,dl,l,dr,r=map(int,line.split())
        w=unpack(l,dl)+tuple(undo(unpack(r,dr)))
        assert len(w)==dl+dr and play(target,w)[24:]==frames[f][24:]
        out.append((f,w))
    return out,p.stderr.strip()


def shallow(exe):
    # Compare the split join to an independent literal 0..4 search on a
    # planted full state. Both results price the same full corner endpoint.
    target=play(frames[0],(1,10,3))
    pairs,_=halves(exe,target,2)
    got={}
    for f,w in pairs:
        k=(f,play(target,w)[:24]);got[k]=min(got.get(k,99),len(w))
    goals={f[24:]:[] for f in frames}
    for i,f in enumerate(frames):goals[f[24:]].append(i)
    want={}
    def visit(s,d):
        for f in goals.get(s[24:],()):
            k=(f,s[:24]);want[k]=min(want.get(k,99),d)
        if d<4:
            for m in moves:visit(step(s,m),d+1)
    visit(target,0)
    assert got==want,(len(got),len(want))
    return len(got)


def main():
    start=perf_counter()
    label,ident,h,word=TARGET.read_text().split()
    target=bytes.fromhex(h);known=tuple(int(c,16) for c in word)
    assert label=='B04' and len(known)<=21 and play(target,known) in frames
    assert check(target,known,21) in frames
    stripe=next(r for r in json.loads((HERE/'results/global-checker-stripe-residual-gate.json').read_text())['rows']
                if r['label']==label)
    from global_checker_guard_slice_seeds import S
    assert target[24:36].hex()==stripe['edge']
    assert bytes(target[i] for i in S[stripe['side']]).hex()==stripe['selected_palette']
    corners=set(corner_tree())
    assert len(corners)==11520 and target[:24] in corners
    raw=BANK.read_bytes();assert sha256(raw).hexdigest()==BANK_HASH
    bank={bytes.fromhex(c):tuple(int(m,16) for m in w)
          for c,w in json.loads(gzip.decompress(raw))['solutions'].items()}
    assert len(bank)==11520
    for c,w in bank.items():
        assert play(c+solved[24:],w)==solved
        assert play(identity,w)[24:36]==identity[24:36]
    # Rotate each physical corner-only certificate to each goal frame.
    rotated=[]
    renamings=[]
    for f,rot in enumerate(rotations):
        ren=[rename(rot,[m])[0] for m in range(16)]
        renamings.append(ren)
        row=[]
        for c,w in bank.items():
            y=step(c+solved[24:],rot)
            assert play(y,tuple(ren[m] for m in w))==frames[f]
            row.append((y[:24],w))
        rotated.append(row)
    setup=perf_counter()-start
    with tempfile.TemporaryDirectory(prefix='fto-body-corner-') as td:
        exe=Path(td)/'join'
        subprocess.run(['c++','-O3','-std=c++17',
                        str(HERE/'global_checker_body_corner_gate.cpp'),'-o',str(exe)],
                       check=True,timeout=30)
        control=shallow(exe)
        planted=play(frames[0],(1,10,3,4,2,12,8,7,11,0))
        planted_pairs,_=halves(exe,planted,5)
        assert any(f==0 and play(planted,w)==frames[0] for f,w in planted_pairs)
        pairs,stats=halves(exe,target,5)
        audit=Path(td)/'count'
        subprocess.run(['c++','-O3','-std=c++17',
                        str(HERE/'global_checker_body_corner_count.cpp'),'-o',str(audit)],
                       check=True,timeout=30)
        independent=list(map(int,subprocess.check_output([audit],input=half_input(target,5),
                            text=True,timeout=30).split()))
        assert len(independent)==12 and sum(independent)==len(pairs)
    # A corner permutation and goal frame determine the effect on all
    # possible starting corners. Retain its cheapest witnessed alignment.
    align={}
    for f,w in pairs:
        p=play(identity,w)[:24]
        k=(f,p)
        if k not in align or (len(w),w)<(len(align[k]),align[k]):align[k]=w
    join_done=perf_counter()
    winners={};products=0
    for (f,p),u in align.items():
        for final,v in rotated[f]:
            if len(u)+len(v)>21:continue
            c=bytearray(24)
            for i,j in enumerate(p):c[j]=final[i]
            c=bytes(c)
            if c not in corners:continue
            products+=1
            w=u+tuple(renamings[f][m] for m in v)
            if c not in winners or (len(w),w)<(len(winners[c][1]),winners[c][1]):
                winners[c]=(f,w)
    # Reconstruct every distinct winning full state, then check a
    # deterministic spread in the independent geometric model.
    rows=[]
    for i,(c,(f,w)) in enumerate(sorted(winners.items())):
        x=c+target[24:]
        assert play(x,w)==frames[f] and len(w)<=21
        if i%max(1,len(winners)//32)==0:assert check(x,w,21)==frames[f]
        rows.append(f'{c.hex()}\t{f}\t{"".join(format(m,"x") for m in w)}\n')
    out=HERE/'results/global-checker-body-corner-witnesses.tsv.gz'
    with gzip.GzipFile(filename=str(out),mode='wb',mtime=0) as z:z.write(''.join(rows).encode())
    hist=Counter(len(w) for f,w in winners.values())
    bank_costs=Counter(map(len,bank.values()))
    assert bank_costs[0]==1 and min(d for d in bank_costs if d)>0
    capacity={}
    if not pairs:
        # Independent of the fixed corner choice: each charged alignment
        # costs at least 11. Its remaining bank translates injectively.
        for budget in (21,23):
            per=sum(n for d,n in bank_costs.items() if d<=budget-11)
            capacity[budget]=dict(max_corners_per_alignment=per,
                alignments_needed_for_full_fiber=(len(corners)+per-1)//per)
    report=dict(scope='One B04 physical edge+center body; all corners. '
        'All <=10 body alignments to 12 goals, then pinned corner-only bank, additive <=21. '
        'No unrestricted-distance or whole-slice claim.',
        target_label=label,target_id=ident,target_body=target[24:].hex(),
        target_sha256=sha256(TARGET.read_bytes()).hexdigest(),bank_sha256=BANK_HASH,
        corner_population=len(corners),half_depth=5,shallow_literal_control_keys=control,
        planted_ten_turn_alignment_recovered=True,independent_sorted_meet_counts=independent,
        native_join=stats,alignment_pairs=len(pairs),distinct_corner_actions_by_goal=len(align),
        accepted_products=products,covered=len(winners),uncovered=len(corners)-len(winners),
        bank_cost_histogram=dict(sorted(bank_costs.items())),
        full_fiber_necessary_alignment_capacity=capacity,
        witnessed_costs=dict(sorted(hist.items())),known_target_in_union=target[:24] in winners,
        setup_seconds=round(setup,3),join_and_controls_seconds=round(join_done-start-setup,3),
        total_seconds=round(perf_counter()-start,3),
        witness_sha256=sha256(out.read_bytes()).hexdigest())
    (HERE/'results/global-checker-body-corner-gate.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
