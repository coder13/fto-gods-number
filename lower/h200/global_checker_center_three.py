"""Compress pure centre 3-cycle certificates by geometric conjugation."""
import argparse
from collections import Counter
import json
from pathlib import Path

from global_checker_center_kernel import word
from model import group_actions, identity, moves, play, require, step


def inverse(p):
    return bytes(p.index(i) for i in range(len(p)))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kernel",type=Path)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    require(not a.output.exists(),"fresh output")
    r=json.loads(a.kernel.read_text())
    from family_wave_mixed_incidence_verify import AS, BS
    def action(ca,cb):
        p=bytearray(identity)
        for sites,code in ((AS,ca),(BS,cb)):
            for i,j in enumerate(sites):p[j]=sites[(code>>(4*i))&15]
        return bytes(p)
    entries={}
    for ca,cb,u,du,v,dv in r["pure_three"]:
        w=word(u,du)+[m^8 for m in reversed(word(v,dv))]
        g=action(ca,cb)
        require(play(identity,w)==g,"seed replay")
        entries[g]=w
    require(len(entries)==880,"all pure 3-cycles")
    maps=[]
    for p,_ in group_actions():
        ip=inverse(p)
        conjugates=[step(ip,step(m,p)) for m in moves]
        require(all(m in moves for m in conjugates),"move conjugation")
        maps.append((p,ip,[moves.index(m) for m in conjugates]))
    remaining=set(entries); orbits=[]
    while remaining:
        seed=min(remaining,key=lambda g:(len(entries[g]),g))
        orbit={step(ip,step(seed,p)) for p,ip,_ in maps}
        require(orbit<=set(entries) and orbit<=remaining,"orbit partition")
        w=entries[seed]
        for p,ip,mm in maps:
            target=step(ip,step(seed,p))
            require(play(identity,[mm[m] for m in w])==target,"conjugate replay")
        orbits.append(dict(size=len(orbit),cost=len(w),
                           scramble="".join(format(m,"x") for m in w)))
        remaining-=orbit
    result=dict(pure_cycles=len(entries),orbits=orbits,
                orbit_cost_histogram=dict(Counter(x["cost"] for x in orbits)),
                checked_conjugates=len(orbits)*len(maps),
                scope="Each pure 3-cycle on either centre palette has a <=12-turn "
                      "scramble fixing all other labelled sites. Geometric conjugation "
                      "preserves turn count. Products add costs.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":main()
