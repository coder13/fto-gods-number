"""Lift the checkpoint witness through solved-state symmetries and inversion."""
import argparse
import hashlib
import json
from pathlib import Path

from global_checker_checkpoint_witness import verify, covered
from global_checker_target_ownership import Canonical
from global_checker_face_transversal import inv, mul
from model import solved, step, require


def run(witness, inventory):
    data=json.loads(witness.read_text())
    verify(data,inventory)
    def read(name):
        raw=(inventory/name).read_bytes()
        return [raw[i:i+36] for i in range(0,len(raw),36)]
    a,b=read("q11"),read("q12")
    target=bytes.fromhex(data["site_permutation"])
    can=Canonical()
    images=set()
    count=0
    for i,(p,c) in enumerate(can.group):
        if can.apply(solved,i)!=solved:continue
        count+=1
        h=mul(inv(p),mul(target,p))
        state=step(solved,h)
        require(state==can.apply(step(solved,target),i), "conjugate state")
        for t in (h,inv(h)):
            s=step(solved,t)
            require(s[36:]==solved[36:], "centre preservation")
            images.add(s)
            require(not covered(t,a,b) and not covered(t,b,a) and
                    not covered(t,b,b), "orbit exclusion")
    return dict(solved_preserving_symmetries=count,
                distinct_states_with_inverses=len(images),
                state_set_sha256=hashlib.sha256(b"".join(sorted(images))).hexdigest(),
                scope="Excluded centre checkpoint routes only. Unrestricted distances unknown.")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("witness",type=Path)
    p.add_argument("inventory",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    a.output.write_text(json.dumps(run(a.witness,a.inventory),indent=2)+"\n")
