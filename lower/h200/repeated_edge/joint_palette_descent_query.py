"""Measure common-descent rejection on a frozen target body panel."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from family_wave_mixed_incidence_verify import AS
from model import corner_tree, group_actions, moves, play, require, solved, step
from global_checker_palette_masks import REGION


def sha(b):return sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("bundle","mask","mask_report","output"):p.add_argument(name,type=Path)
    p.add_argument("--region",type=Path,default=REGION)
    p.add_argument("--stride",type=int,default=64)
    p.add_argument("--reference",type=Path,help="independent direct-lookahead report on the same panel")
    a=p.parse_args()
    require(a.stride>0 and not a.output.exists(),"fresh output and positive stride")
    start=time.perf_counter()
    m=json.loads((a.bundle/"manifest.json").read_text())
    files={n:(a.bundle/n).read_bytes() for n in m["sha256"]}
    require(all(sha(b)==m["sha256"][n] for n,b in files.items()),"bundle")
    mr=json.loads(a.mask_report.read_text());mask=a.mask.read_bytes()
    require(mr["format"]=="canonical-descents-nonascending-u32le-v2","mask format")
    require(mr["mask_sha256"]==sha(mask) and mr["bundle_manifest_sha256"]==
            sha((a.bundle/"manifest.json").read_bytes()),"mask hashes")
    rm=json.loads((a.region/"manifest.json").read_text());raw=(a.region/"bodies.tsv").read_bytes()
    require(sha(raw)==rm["sha256"]["bodies.tsv"],"region")
    bodies=[]
    for l in raw.decode().splitlines():
        i,b=l.split();require(int(i)==len(bodies) and len(bytes.fromhex(b))==36,"body")
        bodies.append(bytes.fromhex(b))
    require(len(bodies)==8192,"body count")
    syms=[(p,c+bytes(196)) for p,c in group_actions()
          if {p[i] for i in AS}==set(AS) and {c[i] for i in m["colours"]}==set(m["colours"])]
    gm=mr["symmetry_move_images"]
    def mapping(p):
        ip=bytes(p.index(i) for i in range(60))
        return [moves.index(step(ip,step(v,p))) for v in moves]
    require(gm==[mapping(p) for p,c in syms],"symmetry convention")
    side=files["side-action-u8.bin"][:60]
    sm=mapping(side)
    corners=sorted(corner_tree())
    require(files["corners.bin"]==b"".join(corners),"corner order")
    selected=bodies[::a.stride]
    rng=Random(20270101);controls=[]
    for i in range(256):
        controls.append(rng.choice(corners)+rng.choice(selected))
        controls.append(play(solved,[rng.randrange(16) for _ in range(i%24)]))
    prepared=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="fto-descent-query-") as tmp:
        d=Path(tmp)
        def put(n,b):(d/n).write_bytes(b)
        for n,b in files.items():put(n,b)
        for n,b in [("joint-cs",files["corner-sym-u16le.bin"]),
                    ("joint-side",files["side-corner-u16le.bin"]),
                    ("joint-dist",files["distance-u8.bin"]),
                    ("joint-sp",files["palette-site-u8.bin"]),
                    ("joint-sc",files["palette-colour-u8.bin"]),
                    ("joint-action",files["side-action-u8.bin"]),
                    ("joint-sites",bytes(m["sites"])),
                    ("joint-colours",bytes(m["colours"].index(i) if i in m["colours"] else 255 for i in range(60))),
                    ("corners",b"".join(corners)),("moves",b"".join(moves)),("syms",b"".join(p+c for p,c in group_actions()[::36])),
                    ("sites",bytes(m["sites"])*2),("colours",bytes([255])*60),
                    ("allow",bytes(256)),("starts",b""),("joint-controls",b""),
                    ("descent",mask),("gm",bytes(x for row in gm for x in row)),("sm",bytes(sm)),
                    ("controls",b"".join(controls)),("bodies",b"".join(selected))]:
            put(n,b)
        exe=d/"query"
        subprocess.run(["c++","-O3","-std=c++17",str(Path(__file__).with_suffix(".cpp")),"-o",str(exe)],check=True)
        setup=time.perf_counter()
        result=json.loads(subprocess.check_output([str(exe),str(d)],text=True))
    end=time.perf_counter()
    require(all(r["disjoint_descents"]<=r["both_tight"]<=r["joint_pass"] and r["common_move_pass"]<=r["joint_pass"]-r["disjoint_descents"] for r in result["runs"]),"mass")
    reference_hash=None
    if a.reference:
        refraw=a.reference.read_bytes();ref=json.loads(refraw)
        require(ref["stride"]==a.stride and ref["positions"]==len(selected)*11520 and
                ref["region_sha256"]==sha(raw) and
                ref["bundle_manifest_sha256"]==mr["bundle_manifest_sha256"],"reference scope")
        for x,y in zip(result["runs"],ref["lookahead"]):
            require(x["budget"]==y["budget"] and x["joint_pass"]==y["joint"] and
                    x["common_move_pass"]==y["look_joint"],"direct lookahead reference")
        reference_hash=sha(refraw)
    report=dict(reference_sha256=reference_hash,scope="When both projected distances equal positive budget k, a solution within k "
                "requires a common first descending move. Disjoint masks reject only that projection case.",
                positions=len(selected)*11520,stride=a.stride,region_sha256=sha(raw),
                mask_sha256=sha(mask),bundle_sha256=mr["bundle_manifest_sha256"],
                prepare_seconds=prepared-start,setup_seconds=setup-prepared,query_seconds=end-setup,
                result=result)
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))


if __name__=="__main__":main()
