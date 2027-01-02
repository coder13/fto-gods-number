"""Count distinct centre-preserving actions through a bounded checkpoint.

A free rotation is allowed at the checkpoint and endpoint. Every resulting
segment is represented as h = q p^-1 r, with r a free rotation, when the
centre projections of solved.q and solved.r^-1.p meet. The count is on
corner/edge site actions, after fixing the solved centre colours.
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_face_transversal import inv, mul
from model import allow, identity, moves, rotations, solved, step, require

HERE=Path(__file__).resolve().parent
SITES=tuple(AS)+tuple(BS)


def setup(left,right):
    palettes=[{c:i for i,c in enumerate(sorted({solved[j] for j in side}))}
              for side in (AS,BS)]
    def code(s):
        require(all(s[j] in palettes[k//12] for k,j in enumerate(SITES)),
                "compatible palette")
        return sum(palettes[k//12][s[j]]<<(2*k) for k,j in enumerate(SITES))
    perms=[[SITES.index(m[j]) for j in SITES] for m in moves]
    frames=[]
    for r in rotations:
        require(sorted(r[:36])==list(range(36)), "corner edge rotation")
        f=step(solved,inv(r))
        frames.append((code(f),r[:36]))
    data=[str(left),str(right),str(len(frames)),str(left+right)]
    data += [str(x) for m in moves for x in m[:36]]
    data += [str(x) for p in perms for x in p]
    data += list(map(str,allow))
    for c,r in frames:data += [str(c),*map(str,r)]
    data.append(str(code(solved)))
    return " ".join(data)+"\n"


def fingerprint(a,b):
    def fp(xs):
        total=xor=0
        for x in xs:
            h=1469598103934665603
            for c in x:h=((h^c)*1099511628211)&((1<<64)-1)
            total=(total+h)&((1<<64)-1);xor^=h
        return [str(total),str(xor)]
    return fp(a)+fp(b)


def direct(depth, normal=False):
    # Independent control: enumerate complete face scrambles, without the
    # normal grammar or a half-route join, then append a free rotation.
    restore={step(solved,inv(r))[36:]:r for r in rotations}
    require(len(restore)==12, "distinct centre frames")
    a,b=set(),set()
    def visit(p,d,last):
        c=step(solved,p)[36:]
        if c in restore:
            h=mul(p,restore[c])[:36]
            b.add(h)
            if d<depth:a.add(h)
        if d<depth:
            for i,m in enumerate(moves):
                if not normal or last==16 or allow[16*last+i]:
                    visit(mul(p,m),d+1,i)
    visit(identity,0,16)
    return len(a),len(b),fingerprint(a,b)


def kernel_lower():
    from math import factorial
    from global_checker_face_transversal import certify
    from global_checker_fixed13_ceiling import projection_group
    from model import parity
    order, tables, _=certify(moves[:8])
    from global_checker_face_transversal import member
    require(all(member(r,tables) for r in rotations), "rotation membership")
    for side in (AS,BS):
        require(all({m[i] for i in side}==set(side) and
                    parity([side.index(m[i]) for i in side])==0 for m in moves),
                "even centre action")
    corners,cs=projection_group((3,4,6,7),0,24)
    require(len(corners)==11520 and all(m[:24] in cs for m in moves) and
            len({bytes(solved[i] for i in p) for p in corners})==11520,
            "faithful corner colours")
    require(all(sorted(m[24:36])==list(range(24,36)) and parity(m[24:36])==0
                for m in moves), "edge labels")
    cap=(factorial(12)//2)**2
    require(order%cap==0, "kernel order")
    return order//cap


def native(left,right):
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/"count"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_checkpoint.cpp"),
                        "-o",str(exe)],check=True)
        return json.loads(subprocess.check_output([exe],input=setup(left,right),text=True))


def direct_native_control():
    # Independent full-scramble DFS; exercises nonidentity centre returns.
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/"direct"
        subprocess.run(["c++","-O3","-std=c++17",
                        str(HERE/"global_checker_checkpoint_direct.cpp"),
                        "-o",str(exe)],check=True)
        return json.loads(subprocess.check_output([exe],input=setup(4,4),text=True))


def run():
    start=perf_counter()
    for m in moves:
        require(all({m[i] for i in side}==set(side) for side in (AS,BS)),
                "centre orbit")
    for r in rotations:
        ri=inv(r)
        require(all(mul(mul(ri,m),r) in moves for m in moves),
                "rotation conjugates turns")
    control=native(2,2)
    a,b,fp=direct(4)
    require((control["actions_le11"],control["actions_le12"],control["fingerprints"])==
            (a,b,fp),"independent small control")
    medium=native(4,4)
    independent=direct_native_control()
    require((medium["actions_le11"],medium["actions_le12"],medium["fingerprints"])==
            (independent["short"],independent["long"],independent["fingerprints"]),
            "nontrivial direct control")
    out=native(6,6)
    require(out["actions_le11"]<=out["actions_le12"],"monotonicity")
    n=out["actions_le11"]*out["actions_le12"]
    kernel=kernel_lower()
    require(kernel==2759049216000, "kernel census")
    return dict(**out,product_upper=n,center_site_kernel_lower=kernel,
                balanced_12_12_product_upper=out["actions_le12"]**2,
                balanced_12_12_insufficient=out["actions_le12"]**2<kernel,
                insufficient=n<kernel,control=[[2,2],[4,4]],
                seconds=round(perf_counter()-start,3),
                scope="Checkpoint at a solved centre colouring, with <=12 and <=11 "
                      "turns in the two segments. Counts corner/edge actions, "
                      "not full solutions. Product is an upper bound, not an "
                      "exact union or a global diameter result.")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path)
    a=ap.parse_args()
    out=json.dumps(run(),indent=2)+"\n"
    if a.output:a.output.write_text(out)
    print(out,end="")
