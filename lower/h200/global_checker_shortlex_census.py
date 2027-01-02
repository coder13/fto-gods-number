"""Derive exact labelled shortlex rules through depth six and count survivors."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
from model import allow,moves,identity,play
from global_checker_shortlex import rank,normal

HERE=Path(__file__).resolve().parent


def run(depth):
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/"census"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_shortlex_census.cpp"),
                        "-o",str(exe)],check=True)
        data=" ".join(str(x) for p in moves for x in p)+" "+" ".join(map(str,allow))
        cert=Path(d)/"rules.txt"
        result=json.loads(subprocess.check_output([str(exe),str(depth),str(cert)],input=data,text=True))
        rules=cert.read_bytes()
        for line in rules.decode().splitlines():
            a,b=line.split()
            if not normal(a) or not rank(b)<rank(a):
                raise AssertionError("rule order")
            if play(identity,[int(c,16) for c in a]) != play(identity,[int(c,16) for c in b]):
                raise AssertionError("rule identity")
        if len(rules.splitlines())!=sum(result["rules_by_depth"]):
            raise AssertionError("rule count")
        result["verified_rules_sha256"]=sha256(rules).hexdigest()
    plain=list(map(int,result["normal_counts"]))
    pruned=list(map(int,result["pruned_counts"]))
    if plain[5]!=449280 or any(b>a for a,b in zip(plain,pruned)):
        raise AssertionError("count control")
    result["ball_23_normal"]=str(sum(plain))
    result["ball_23_pruned"]=str(sum(pruned))
    result["rotation_classes"]=str(31408133379194880000000)
    result["scope"]="Labelled-site shortlex identities; counts bound routes, not exact distances."
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--depth",type=int,default=6,choices=range(2,7))
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    out=json.dumps(run(a.depth),indent=2)+"\n"
    if a.output:a.output.write_text(out)
    print(out,end="")
