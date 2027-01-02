"""Measure how much dropping corners compresses the lifted starting ball."""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

import single_target as single
from family_wave_body_pilot_audit import sha
from model import require, solved


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    require(single.digest(a.model) == single.MODEL_SHA, "model digest")
    a.output.mkdir(parents=True, exist_ok=False)
    t = perf_counter()
    with tempfile.TemporaryDirectory(prefix="fto-projection-profile-") as tmp:
        tmp = Path(tmp)
        (tmp/"model").symlink_to(a.model.resolve())
        (tmp/"candidate").write_bytes(single.encode(solved))
        src = (single.HERE/"single_target.cpp").read_text()
        tail = "int main(int argc,char** argv)try{return exact::run(argc,argv);}"
        require(src.count(tail)==1, "library entry point")
        (tmp/"fto_single_target_library.inc").write_text(src.replace(tail,
            "int unused_single_entry(int argc,char** argv)try{return exact::run(argc,argv);}"))
        exe = tmp/"profile"
        subprocess.run(["c++","-std=c++20","-O3","-pthread","-I",str(tmp),"-I",str(single.HERE),
                        str(Path(__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
        run = subprocess.run([str(exe)],cwd=tmp,text=True,capture_output=True,check=True)
    (a.output/"native.log").write_text(run.stdout+run.stderr)
    lines = [l.split() for l in run.stdout.splitlines() if l.startswith("profile_")]
    _, total, projected, coloured = lines[0]
    layers = []
    for _,d,rows,groups,extra,mx in lines[1:-1]:
        layers.append(dict(min_depth=int(d), rows=int(rows), groups=int(groups),
                           extra=int(extra), max_multiplicity=int(mx)))
    result = dict(base=8, total_rows=int(total), projected_site_colour=int(projected),
        projected_colour_only=int(coloured), layers=layers, wall_seconds=perf_counter()-t,
        model_sha256=single.MODEL_SHA,
        source_sha256=sha((single.HERE/"single_target.cpp").read_bytes()),
        scope="Per edge bucket, project lifted rows to centre colours and labelled sites. "
              "Rows are assigned to the minimum depth of their projected group. "
              "Corner multiplicity must be retained for full coverage.")
    (a.output/"report.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
