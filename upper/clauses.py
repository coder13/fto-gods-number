"""Append finite subproblem data to the generic Lean hitting-set verifier."""
import sys
rows = [[i for i in range(27) if int(m) >> i & 1] for m in open(sys.argv[1])]
assert len(rows) == 55
print("def joint : List Row := [\n  " + ",\n  ".join(map(str, rows)) + "]")
