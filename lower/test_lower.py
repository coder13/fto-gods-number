"""Small CPU-only regressions. Run python3 -B lower/test_lower.py BUILD_DIR."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import frame_cases as frames

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "data" / "lower-build"
if __name__ == "__main__" and len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
    BUILD = Path(sys.argv.pop(1)).resolve()
NO_PDB = ["--no-default-pdbs", "--no-vertex-pdb", "--no-center-pdb", "--no-center-pair-pdb"]


class LowerTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "data").mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=ROOT / "data")
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)

    def command(self, name, *args, code=0):
        result = subprocess.run([BUILD / name, *args], cwd=self.path, capture_output=True,
                                text=True, timeout=30)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def verify(self, contents, *args, code=0):
        (self.path / "cases").write_text(contents)
        text = self.command("fto_verify_cases", "--jsonl", "--cases", "cases",
                            *NO_PDB, *args, code=code)
        return [r for r in map(json.loads, text.splitlines()) if "name" in r]

    def test_assumption_is_not_a_proof(self):
        skip = ["--start-depth", "1", "--assume-no-solution-through", "0"]
        row, = self.verify("solved|1|1||", *skip, code=5)
        self.assertEqual((row["depth"], row["solution"]), (0, ""))
        self.verify("skip|0||0|R", *skip, code=1)
        c = "lower|1||1|R U"
        checkpoint = ["--checkpoint-out", "resume"]
        row, = self.verify(c, *skip, *checkpoint)
        self.assertEqual(row["conditional_no_solution_through"], 1)
        self.assertNotIn("proved_no_solution_through", row)
        row, = self.verify(c, *checkpoint)
        self.assertFalse(row["resumed"])
        self.assertEqual(row["proved_no_solution_through"], 1)
        resumed, = self.verify(c, *checkpoint)
        self.assertTrue(resumed["resumed"])
        self.assertEqual(resumed["nodes_by_depth"], row["nodes_by_depth"])
        path = self.path / "resume"
        good = path.read_text()
        path.write_text(good.replace('"nodes_by_depth":"1,', '"nodes_by_depth":"7,'))
        row, = self.verify(c, *checkpoint)
        self.assertFalse(row["resumed"])
        path.write_text(good.replace('"version":2', '"version":1'))
        row, = self.verify(c, *checkpoint)
        self.assertFalse(row["resumed"])

    def test_bad_inputs(self):
        self.verify("bad|1oops||1|R U", code=1)
        self.verify("bad|1|2||R U", code=1)
        self.verify("a|1|1||R", "--case-batch-count", "2", "--case-batch-index", "1", code=1)

    def test_candidate_roundtrip(self):
        for mode in [[], ["--jsonl"]]:
            text = self.command("fto_find_candidates", "--samples", "1", "--seed", "1",
                                "--keep", "1", "--scramble-length", "2", "--prove-max-depth",
                                "2", *NO_PDB, *mode)
            if mode:
                text = "\n".join(json.dumps(json.loads(line)) for line in text.splitlines())
            (self.path / "input").write_text(text)
            args = ["--input", "input", "--out", "out"]
            self.command("fto_extract_cases", *args)
            output = (self.path / "out").read_text()
            rows = self.verify(output)
            self.assertEqual([r["found"] for r in rows], [False, True])
            self.assertEqual(rows[0]["proved_no_solution_through"], rows[1]["depth"] - 1)
            (self.path / "input").write_text("{}")
            self.command("fto_extract_cases", *args, code=2)
            self.assertEqual((self.path / "out").read_text(), output)
            (self.path / "input").write_text(json.dumps({"exact_case": "a|0|0||\n#extra"}))
            self.command("fto_extract_cases", *args, code=1)

    def test_shallow_distances(self):
        # Full breadth-first layers, with no same-face or commuting-move pruning.
        solved, moves, _, _ = frames.frame_prefixes()
        words = {solved: []}
        frontier = [solved]
        for _ in range(2):
            next_layer = []
            for s in frontier:
                for i, move in enumerate(moves):
                    child = frames.apply(s, move)
                    if child not in words:
                        words[child] = words[s] + [i]
                        next_layer.append(child)
            frontier = next_layer
        text = "\n".join(f"bfs_{i}|2|{len(w)}||" + " ".join(frames.MOVES[m] for m in w)
                         for i, w in enumerate(words.values()))
        for flags in [[], ["--no-commutation-pruning", "--no-move-ordering"]]:
            rows = self.verify(text, *flags)
            self.assertEqual(len(rows), len(words))
            for state, row in zip(words, rows):
                solution = [frames.MOVES.index(m) for m in row["solution"].split()]
                self.assertEqual(len(solution), len(words[state]))
                self.assertEqual(frames.run(state, solution, moves), solved)

    def test_frame_coverage(self):
        report = self.path / "proof"
        for reduce, count in [(False, 12), (True, 6)]:
            expected = list(frames.cases("R", 0, reduce))
            self.assertEqual(len(expected), count)
            text = "\n".join(f"{n}|0||0|{alg}" for n, alg, _ in expected)
            rows = self.verify(text, "--proof-out", report, "--no-resume-checkpoint")
            self.assertEqual(len(rows), count)
            frames.check_report(report, expected)
            original = report.read_text().splitlines()
            for mutation in [original[:-1], original[:1] + original[2:],
                             [s.replace('"resumed":false', '"resumed":true') for s in original]]:
                report.write_text("\n".join(mutation))
                with self.assertRaises(ValueError):
                    frames.check_report(report, expected)

    def test_fixed_goal_false_positive(self):
        # Every nontrivial solved frame passes a fixed-goal exclusion at zero.
        # Translating back to all goals must find the zero-turn solution.
        solved, moves, goals, prefixes = frames.frame_prefixes()
        for prefix in prefixes[1:]:
            alg = " ".join(frames.MOVES[m] for m in prefix)
            cases = list(frames.cases(alg, 0, False))
            text = "\n".join(f"{n}|0||0|{word}" for n, word, _ in cases)
            rows = self.verify(text, code=5)
            self.assertFalse(rows[0]["found"])
            self.assertEqual([j for j, row in enumerate(rows) if row["found"]],
                             [goals.index(frames.run(solved, prefix, moves))])


if __name__ == "__main__":
    unittest.main()
