"""Count checkerboard blocks meeting each selected named center slice."""
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import act, proj
from global_checker_route import A, B, End


def main():
    plan = json.loads((HERE.parent / "results/global-checker-guard-selected-slices.json").read_text())
    targets = [bytes.fromhex(o["representative"])
               for row in plan["rows"] for o in row["color_orbits"]]
    assert len(targets) == len(set(targets)) == 24
    full_slice = 369600 * 2759049216000
    sides = {}
    for label, faces in (("A", A), ("B", B)):
        group = End(faces)
        # The corner and edge coordinates make the full action free.
        assert all(p[24:36] == bytes(range(24, 36)) for p in group.core)
        assert all(p[:24] == bytes(range(24)) for p in group.trit)
        assert len({p[:24] for p in group.core}) == 11520
        assert len({p[24:36] for p in group.trit}) == 81
        core = {proj(p, S[0]) for p in group.core}
        trit = {proj(p, S[0]) for p in group.trit}
        # On this palette one factor acts trivially. Its partner is a group.
        assert len(core) == 1 or len(trit) == 1
        projected = trit if len(core) == 1 else core
        records = []
        for i, target in enumerate(targets):
            orbit = len({act(target, p) for p in projected})
            assert 933120 % orbit == 0
            intersection = 933120 // orbit
            assert full_slice % intersection == 0
            records.append(dict(slice=i, palette_orbit=orbit,
                states_per_touching_block=intersection,
                touching_blocks=full_slice // intersection))
        sides[label] = records
    print(json.dumps(dict(full_slice=full_slice, group_size=933120, sides=sides,
        scope="Fixed-frame blocks for one checkerboard at a time. Each block "
              "meeting a slice contains the stated number of its states. "
              "Counts depend on the native legal-product census and do not "
              "deduplicate blocks across slices or checkerboards."), indent=2))


if __name__ == "__main__":
    main()
