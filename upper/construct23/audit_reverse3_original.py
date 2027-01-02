"""Check one original-body witness against the legacy projected control."""
import gzip
import hashlib
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "lower/h200"))
from model import solved, frames, play, step, moves, identity, group_actions
from global_checker_rectangle_data import A, B
from global_checker_rectangle_membership import sites

source = root / "lower/h200/results/global-reverse3/solutions.tsv.gz"
legacy = root / "lower/h200/results/global-ordinary184"
edge = bytes(24 + int(c, 16) for c in "63142750a89b")
example = solved[:24] + edge + solved[36:]
with gzip.open(source, "rt") as f:
    for line in f:
        raw, word = line.split()
        state = bytes.fromhex(raw)
        if state[24:] == example[24:]:
            break
    else:
        raise AssertionError("no original body")
w = [int(c,16) for c in word]
finish = play(state, w)
assert len(w) <= 23 and finish in frames
zone = bytes(range(24,36)) + bytes(sites)
def project(s):
    return bytes(s[i] for i in zone)
def apply(s,p,c):
    return bytes(c[s[p[i]]] for i in range(60))
swaps = [(p,c) for p,c in group_actions()
         if all(p[p[i]]==i for i in range(60))
         and bytes(p[i]-24 for i in range(24,36))==bytes.fromhex("040506070001020308090a0b")
         and p[36] in sites and apply(solved,p,c)==solved]
assert swaps
def conjugated(p,m):
    return step(p,step(moves[m],p))
ok=[]
for p,c in swaps:
    mapping=[moves.index(conjugated(p,m)) for m in range(16)]
    if {mapping[m]%8 for m in A} != set(B): continue
    assert {mapping[m]%8 for m in B} == set(A)
    assert {p[i] for i in sites} == set(range(36,60)) - set(sites)
    if {apply(f,p,c) for f in frames} != set(frames): continue
    assert apply(example,p,c)==example
    assert project(state)==project(example)
    assert project(apply(state,p,c))==project(apply(example,p,c))
    ok.append(mapping)
assert ok
print(json.dumps({"state":raw,"solution":word,"length":len(w),
 "goal_frame":frames.index(finish),"original_body_matches":True,
 "both_legacy_projected_inputs_equal_negative_control":True,
 "swap_exchanges_axes_and_permutes_goals":True,
 "legacy_negative_scope":"native reverse039 restricted projected architecture; no unrestricted exclusion",
 "solution_archive_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
 "legacy_report_sha256":hashlib.sha256((legacy/"reverse.md").read_bytes()).hexdigest()},indent=2))
