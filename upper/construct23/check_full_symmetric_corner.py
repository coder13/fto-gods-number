"""Serial kernel build for FullSymmetricCorner and its slice control.

Set LEAN_BIN to the Lean 4.37.1 executable. The main lean/ package must
already have been built. Outputs go to a separate directory.
"""
import argparse
import os
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
root = here.parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path("/private/tmp/fto-full-symmetric-check"))
parser.add_argument("--list", action="store_true")
args = parser.parse_args()
seen, visiting, order = set(), set(), []
def visit(name):
    src = here / (name + ".lean")
    if not src.is_file() or name in seen:
        return
    if name in visiting:
        raise RuntimeError(f"Import cycle at {name}")
    visiting.add(name)
    for line in src.read_text().splitlines():
        if line.startswith("import "):
            for dep in line.split()[1:]:
                visit(dep)
    visiting.remove(name)
    seen.add(name)
    order.append(name)
for target in ("FullSymmetricCorner", "EndpointSliceControl"):
    visit(target)
if args.list:
    print("\n".join(order))
else:
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["LEAN_PATH"] = os.pathsep.join(
        [str(out), str(root / "lean/.lake/build/lib/lean")] +
        ([env["LEAN_PATH"]] if env.get("LEAN_PATH") else []))
    lean = env.get("LEAN_BIN", "lean")
    for name in order:
        print(f"Checking {name}", flush=True)
        subprocess.run([lean, "-j1", "-o", str(out / (name + ".olean")),
                        str(here / (name + ".lean"))], env=env, cwd=root, check=True)
