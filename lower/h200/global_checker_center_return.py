"""Obstruct a uniform centre-first 12+11 split by counting matching halves.

The bound counts pairs of normalized scrambles, not distinct states.
A path of length <=11 splits into lengths <=6 and <=5. Normalizing
each half separately preserves its labelled action and cannot increase
length. For a centre-solved target, the intermediate centre colours of
the two halves agree. All compatible solved frames are included.
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_face_transversal import certify
from global_checker_fixed13_ceiling import projection_group
from model import allow, frames, moves, solved, step, require, parity

HERE = Path(__file__).resolve().parent
SITES = tuple(AS) + tuple(BS)


def inputs(left, right):
    require(len(set(SITES)) == 24, "palette sites")
    palettes = [{solved[i]:j for j,i in enumerate(
        sorted({solved[k]:k for k in side}.values(), key=lambda k: solved[k]))}
        for side in (AS, BS)]
    require(all(len(p)==4 for p in palettes), "palette colours")
    def code(s):
        if any(s[i] not in palettes[j//12] for j,i in enumerate(SITES)):
            return None
        return sum(palettes[j//12][s[i]] << (2*j) for j,i in enumerate(SITES))
    perms = [[SITES.index(m[i]) for i in SITES] for m in moves]
    goal = code(solved)
    goals = [code(f) for f in frames]
    compatible = [(i,c) for i,c in enumerate(goals) if c is not None]
    require(goal is not None and compatible, "compatible frames")
    for m,p in enumerate(perms):
        require(all(perms[m^8][p[j]]==j for j in range(24)), "inverse")
    data = [str(left),str(right)]
    data += [str(x) for p in perms for x in p]
    data += list(map(str,allow))
    data += [str(len(compatible)),str(goal)] + [str(c) for _,c in compatible]
    return " ".join(data)+"\n", compatible


def native(left,right):
    data, compatible = inputs(left,right)
    with tempfile.TemporaryDirectory() as td:
        exe = Path(td)/"count"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_center_return.cpp"),
                        "-o",str(exe)],check=True)
        out = json.loads(subprocess.check_output([exe],input=data,text=True))
    return out, compatible


def brute(left,right):
    def layer(s,depth):
        counts = {}
        def visit(s,last,d):
            k=s[36:]
            counts[k]=counts.get(k,0)+1
            if d<depth:
                for m,p in enumerate(moves):
                    if last==16 or allow[16*last+m]:
                        visit(step(s,p),m,d+1)
        visit(s,16,0)
        return counts
    a=layer(solved,left)
    return [sum(a.get(k,0)*v for k,v in layer(f,right).items())
            for f in frames if all({f[i] for i in side}=={solved[i] for i in side}
                                   for side in (AS,BS))]


def run(half=5):
    start=perf_counter()
    from model import identity
    for i,p in enumerate(moves):
        require(step(p,moves[i ^ 8]) == identity and step(p,p) == moves[i ^ 8],
                "order-three face reduction")
        for j,q in enumerate(moves):
            expected = i%8 != j%8 and (i%8 < j%8 or step(p,q) != step(q,p))
            require(bool(allow[16*i+j]) == expected, "normal grammar")
    ctrl, ids=native(3,4)
    require(ctrl["pairs_by_frame"]==brute(3,4), "independent shallow control")
    out, ids=native(half,6)
    pairs=sum(out["pairs_by_frame"])
    order, _, checks=certify(moves[:8])
    # The centre site action preserves two palettes and is even in each.
    # Its order is <= (12!/2)^2. The kernel thus has at least the
    # stated size. Distinct kernel elements have distinct corner/edge
    # actions because these and the fixed centres exhaust the sites.
    # Distinct corner permutations yield distinct corner colours above,
    # and the edge labels are unique. Thus these are distinct coloured
    # states, even before any quotient by free frames. The count of
    # matching pairs already includes all goal frames for each such state.
    from math import factorial
    edge_order=factorial(12)//2
    for side in (AS, BS):
        require(all({m[i] for i in side} == set(side) and
                    parity([side.index(m[i]) for i in side]) == 0 for m in moves),
                "even centre palette action")
    corners, corner_set=projection_group((3,4,6,7),0,24)
    require(len(corners)==11520 and all(m[:24] in corner_set for m in moves),
            "corner projection order")
    require(len({bytes(solved[i] for i in p) for p in corners})==11520,
            "corner colour action is faithful")
    require(all(sorted(m[24:36])==list(range(24,36)) and parity(m[24:36])==0
                for m in moves), "edge projection")
    center_cap=edge_order**2
    require(order % center_cap==0, "kernel lower bound")
    kernel_lower=order//center_cap
    require(kernel_lower==11520*edge_order, "kernel size lower bound")
    require(pairs<kernel_lower, "obstruction")
    return dict(half_depths=[half,6],compatible_frames=[i for i,_ in ids],
                pairs_by_frame=out["pairs_by_frame"],small_keys=out["small_keys"],
                matching_pairs_upper=pairs,full_group_order=order,
                schreier_checks=checks,center_action_upper=center_cap,
                center_site_kernel_lower=kernel_lower,
                shallow_control=[3,4],
                seconds=round(perf_counter()-start,3),
                scope=f"Uniform {half+6}-turn bound for centre-solved residuals only. Counts route pairs "
                      "with multiplicity; not a global distance-24 certificate.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    p.add_argument("--half",type=int,choices=(5,6),default=5)
    a=p.parse_args()
    out=json.dumps(run(a.half),indent=2)+"\n"
    if a.output:a.output.write_text(out)
    print(out,end="")
