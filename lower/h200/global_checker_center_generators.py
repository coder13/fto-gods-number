"""Verify short generators of the full labelled center-only kernel."""
import argparse
from collections import deque
from hashlib import sha256
import json
from math import factorial
from pathlib import Path

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_face_transversal import certify
from model import identity, moves, parity, play, require, solved

HERE=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    require(not a.output.exists(),"fresh output")
    raw=(HERE/"center_kernel_generators.json").read_bytes()
    strings=json.loads(raw)
    require(len(strings)==9 and all(len(w)==10 for w in strings),"generator lengths")
    for sites in (AS,BS):
        require(all({m[i] for i in sites}==set(sites) and
                    parity([sites.index(m[i]) for i in sites])==0 for m in moves),
                "even invariant center action")
    # Independently verify that the corner colour projection is faithful.
    perms={identity[:24]}
    todo=deque(perms)
    colors={}
    while todo:
        x=todo.popleft()
        c=bytes(solved[i] for i in x)
        require(c not in colors or colors[c]==x,"corner colour faithfulness")
        colors[c]=x
        for m in moves:
            y=bytes(x[m[i]] for i in range(24))
            if y not in perms:perms.add(y);todo.append(y)
    require(len(perms)==len(colors)==11520,"corner group")
    generators=[]
    for w in strings:
        g=play(identity,[int(c,16) for c in w])
        require(g[:36]==identity[:36],"center-only action")
        generators.append(g)
    order,_,checks=certify(generators)
    upper=(factorial(12)//2)**2
    require(order==upper,"full alternating product")
    result=dict(generator_sha256=sha256(raw).hexdigest(),scrambles=strings,
                corner_site_group=len(perms),corner_colour_images=len(colors),
                schreier_closure_checks=checks,generated_order=str(order),
                ambient_even_product_order=str(upper),
                conclusion="These nine 10-turn scrambles generate the entire A12 × A12 "
                "center-site kernel fixing all corner and edge sites. Arbitrary "
                "products have unbounded turn cost; this is no 23-turn diameter proof.")
    a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(result,indent=2,ensure_ascii=False))


if __name__=="__main__":main()
