"""Prepare a bounded exact symmetry deduplication of aligned sample blocks."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from model import frames, group_actions, moves, play, require, rotations, solved, step
from global_checker_batch_generate import entry
from global_checker_fixed13_ceiling import SIDE_B, conjugate
from global_checker_corner_audit import B
from global_checker_mixed_offsets import group


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("receipts", type=Path)
    p.add_argument("--limit", type=int)
    p.add_argument("--control", action="store_true",
                   help="check a root and three known equivalent transforms")
    p.add_argument("--witnesses", type=Path,
                   help="write independently replayed component joins as TSV")
    a = p.parse_args()
    require(a.limit is None or a.limit > 0, "positive limit")
    with tempfile.TemporaryDirectory(prefix="fto-block-dedup-") as tmp:
        d = Path(tmp)
        with a.receipts.open() as src, (d/"states").open("wb") as dst:
            n = 0
            for line in src:
                token, variant, *_ = line.split()
                r, word = entry(token, variant)
                state = play(frames[r], word)
                dst.write(state)
                n += 1
                if a.control:
                    dst.write(step(state, moves[B[0]]))
                    dst.write(step(state, rotations[1]))
                    p0, c0 = next((p, c) for p, c in group_actions()
                                  if p != rotations[0] and
                                  {conjugate(p)[m]%8 for m in B} == SIDE_B)
                    dst.write(step(c0, step(state, p0)))
                    n = 4
                    break
                if n == a.limit:
                    break
        syms = []
        for p, c in group_actions():
            z = conjugate(p)
            if {z[m]%8 for m in B} == SIDE_B:
                syms.append(p+c)
        require(len(syms)==288 and n>0, "sample or symmetry count")
        require(n<=100000, "sample exceeds the bounded in-memory index")
        from model import identity
        require(syms[0]==identity+identity, "identity symmetry first")
        (d/"sym").write_bytes(b"".join(syms))
        (d/"rot").write_bytes(b"".join(rotations))
        (d/"solved").write_bytes(solved)
        perms, _, _, _, _ = group()
        with (d/"group").open("wb") as f:
            f.writelines(perms)
        exe = d/"dedup"
        subprocess.run(["c++", "-O3", "-std=c++17",
                        str(Path(__file__).with_suffix(".cpp")), "-o", str(exe)],check=True)
        result = subprocess.check_output([str(exe), str(d), str(n)], text=True)
        states = (d/"states").read_bytes()
        rows = []
        for line in (d/"witnesses").read_text().splitlines():
            i,j,k,g,r = map(int,line.split())
            require(0<=i<n and 0<=j<n and 0<=k<288 and
                    0<=g<len(perms) and 0<=r<12, "witness index")
            x,y = states[60*i:60*i+60],states[60*j:60*j+60]
            site, colour = syms[k][:60],syms[k][60:]
            require(step(step(x,perms[g]),rotations[r])==step(colour,step(y,site)),
                    "independent transport replay")
            rows.append(f"{i}\t{j}\t{k}\t{perms[g].hex()}\t{r}\n")
        if a.witnesses:
            with a.witnesses.open("x") as out:
                out.write("source\ttarget\tsymmetry_index\tsubgroup_permutation\trotation_index\n")
                out.writelines(rows)
        if a.control:
            require(json.loads(result)["preserving_symmetry_classes"]==1,
                    "equivalence control")
        report = json.loads(result)
        report["receipts_sha256"] = hashlib.sha256(a.receipts.read_bytes()).hexdigest()
        report["synthetic_control"] = a.control
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
