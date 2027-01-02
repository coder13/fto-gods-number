"""Audit necessary capacity barriers for uniform center-pair transfers."""
from pathlib import Path
import json

root = Path(__file__).resolve().parent
rows = [json.loads(line) for line in (root / "center-word-fiber-fast-run.log").read_text().splitlines()
        if line.startswith("{")]
layers = {r["depth"]: r["max_entry"] for r in rows if r.get("stage") == "layer"}
assert set(layers) == set(range(1, 21))
assert next(r for r in rows if r.get("stage") == "complete")
population = 239500800 * 11520
# At depth zero each of the 12 goal center pairs occurs once.
upper19 = 1 + sum(layers[n] for n in range(1, 20))
assert upper19 < population
sources = json.loads((root / "center-word-all-sources-verified.json").read_text())
assert sources["fiber_population"] == population
assert sources["source_count20_below_population"] == sources["source_candidates"]
two = json.loads((root / "fiber-two-move-cover.json").read_text())
assert max(map(int, two["source_target_degree_histogram"])) == 2
assert two["matching_pairs"] == two["component_matching_upper_bound"]
assert two["minimum_source_fibers"] == two["targets"] - two["matching_pairs"]
out = dict(scope="Uniform whole-center-pair source fibers, with one fixed tail per target and "
                 "total budget 23. This does not exclude state-dependent tails or finer fibers.",
           fiber_population=population, global_upper_words_through19=upper19,
           source_candidates_with_three_move_tails=sources["source_candidates"],
           maximum_candidate_words_through20=sources["max_words20"],
           rejected_three_move_routes=sources["three_turn_routes_rejected"],
           minimum_routing_source_fibers=two["minimum_source_fibers"],
           interpretation="A tail of at least four turns would require a uniformly solved "
                          "source within 19, impossible by the global word bound. All "
                          "enumerated three-turn source fibers fail the 20-turn bound. "
                          "Only at-most-two-turn routes remain for these targets. "
                          "The matching certifies the routing minimum, not the existence "
                          "of full-state solutions for the selected sources.")
(root / "uniform-fiber-barrier.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out))
