"""Exhaustively audit the native edge catalogue and its transport map."""
import argparse
import io
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

from model import group_actions
from pair_minimum import write_actions

HERE=Path(__file__).resolve().parent


def run():
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        for src,exe in (("pair_minimum.cpp","native"),("global_checker_catalogue_audit.cpp","audit")):
            subprocess.run(["c++","-O3","-std=c++17",str(HERE/src),"-o",str(d/exe)],check=True)
        actions=io.StringIO()
        write_actions(actions)
        catalogue=subprocess.check_output([str(d/"native"),"--edge-census"],
                                          input=actions.getvalue().encode())
        with (d/"input").open("w") as f:
            for p,c in group_actions():
                print(*(x-24 for x in p[24:36]),file=f)
                print(*(x-24 for x in c[24:36]),file=f)
            print(416888,file=f)
            for line in catalogue.decode().splitlines():
                edge,stab=line.split()
                print(*(int(x,16) for x in edge),stab,file=f)
        with (d/"input").open() as f:
            result=json.loads(subprocess.check_output([str(d/"audit")],stdin=f))
    result["native_catalogue_sha256"] = sha256(catalogue).hexdigest()
    if result["normalized_edges"]!=19958400 or result["legal_edges"]!=239500800:
        raise AssertionError("mass")
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    out=json.dumps(run(),indent=2)+"\n"
    if a.output:a.output.write_text(out)
    print(out,end="")
