"""Compare the physical slice-6 edge signatures to the earlier corner bank.

Requires SliceSignature and ExtendedCorner oleans on LEAN_PATH.
This is a finite native comparison, not a kernel proof of the comparison.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

SOURCE = """import SliceSignature
import ExtendedCorner
open Fto Fto.Construct23.SliceSignature Fto.Construct23.ExtendedCorner
#eval IO.println (String.intercalate "," ((List.finRange 12).flatMap fun r =>
  (List.finRange 48).map fun c => toString (sig (r,c))))
#eval IO.println (String.intercalate "," ((List.finRange 29).flatMap fun i =>
  (List.finRange 12).flatMap fun r => (List.finRange 48).map fun c =>
    toString (code (Symmetry.act (r,c) (base i)))))
"""

def main():
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "Export.lean"
        src.write_text(SOURCE)
        result = subprocess.run([os.environ.get("LEAN_BIN", "lean"), "-j1", str(src)],
                                check=True, text=True, capture_output=True)
    lines = result.stdout.strip().splitlines()
    assert len(lines) == 2
    new, old = (line.split(",") for line in lines)
    assert len(new) == len(set(new)) == 576
    assert len(old) == 29 * 576
    assert all(x.isdigit() for x in new + old)
    overlap = set(new) & set(old)
    print(json.dumps({
        "slice_signatures": len(new),
        "prior_endpoint_symmetry_keys": len(old),
        "distinct_prior_signatures": len(set(old)),
        "shared_signatures": len(overlap),
        "new_signature_sha256": hashlib.sha256(lines[0].encode()).hexdigest(),
        "prior_signature_sha256": hashlib.sha256(lines[1].encode()).hexdigest(),
        "scope": "Fixed slice-6 fiber versus the 29 transported earlier corner-bank bases. "
                 "Finite comparison is native. Lean disjoint_prior proves the implication "
                 "from unequal physical edge codes. Other inventories are not checked."
    }, indent=2))
    if overlap:
        raise SystemExit("Shared edge signatures require a full-state comparison")

if __name__ == "__main__":
    main()
