"""Compare complete cold seed inventories on identical frozen inputs."""
import argparse
import json
import time
from pathlib import Path

from pooled_two_turn_closure import load_seed, require
from pooled_fast_seed import load_fast


def main(schedule, seed):
    start = time.perf_counter()
    reference = load_seed(schedule, seed)
    middle = time.perf_counter()
    optimized = load_fast(schedule, seed)
    end = time.perf_counter()
    require(reference == optimized, "cold seed inventories differ")
    bodies, available, _, missing = optimized
    return dict(bodies=len(bodies), selected_witnesses=sum(map(len, available.values())),
                missing=missing, reference_seconds=round(middle-start, 3),
                optimized_seconds=round(end-middle, 3),
                scope="Single cold CPU trial, identical complete inventories. The optimized loader dual-replays selected witnesses.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("schedule", type=Path)
    p.add_argument("seed", type=Path)
    a = p.parse_args()
    print(json.dumps(main(a.schedule, a.seed), indent=2))
