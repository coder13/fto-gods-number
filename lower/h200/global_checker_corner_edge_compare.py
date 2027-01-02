"""Compare projected corner+edge ball membership against existing gates."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

from global_checker_corner_edge_quotient import make_queries, HERE
from model import moves, require, step


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("ball","baseline","descent","descent_report","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    require(not a.output.exists(),"fresh output")
    ball=json.loads(a.ball.read_text())
    require(ball["rows"][-1]["depth"]==8,"radius eight")
    report=json.loads(a.descent_report.read_text())
    require(sha256(a.descent.read_bytes()).hexdigest()==report["mask_sha256"]==
            "cdc2c59098c0865aa456917529b788b14819fbb46b8b9b0afb8716b3ef6e8268","descent")
    queries=make_queries()
    require(len(queries)==len(ball["query_distances"]),"query count")
    with tempfile.TemporaryDirectory(prefix="fto-corner-edge-compare-") as tmp:
        d=Path(tmp)
        for f in a.baseline.iterdir():
            if f.is_file() and f.name!="starts":
                (d/f.name).symlink_to(f.resolve())
        (d/"starts").write_bytes(b"")
        (d/"descent").symlink_to(a.descent.resolve())
        (d/"gm").write_bytes(bytes(x for row in report["symmetry_move_images"] for x in row))
        side=(d/"joint-action").read_bytes()[:60]
        inv=bytes(side.index(i) for i in range(60))
        (d/"sm").write_bytes(bytes(moves.index(step(inv,step(m,side))) for m in moves))
        (d/"queries").write_bytes(b"".join(queries))
        exe=d/"compare"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_corner_edge_compare.cpp"),
                        "-o",str(exe)],check=True)
        masks=json.loads(subprocess.check_output([str(exe),str(d)],text=True))
    require(len(masks)==len(queries),"mask count")
    ds=ball["query_distances"]
    for i in range(1152,1224):
        require(masks[i] & (1 << (max(1,(i-1152)%9)-1)) or (i-1152)%9==0,
                "planted gate")
    def counts(start,end):
        out={}
        for k in range(1,9):
            c=Counter((bool(masks[i] & (1<<(k-1))),0<=ds[i]<=k)
                      for i in range(start,end))
            out[str(k)]={f"baseline={b},corner_edge={e}":v for (b,e),v in sorted(c.items())}
        return out
    out=dict(roots=counts(0,128),continuations=counts(128,1152),
             scope="Necessary gates only, frozen roots and random four-turn continuations. "
                   "No full solutions or global coverage credited.")
    a.output.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
