"""Translate a native regular FTO lower-bound question into fixed-goal cases."""
import argparse
import ast
import json
import re
from pathlib import Path

LEAN = Path(__file__).resolve().parents[1] / "lean" / "Fto"
FACES = "R L U D F B BR BL".split()
MOVES = FACES + [face + "'" for face in FACES]


def tables(name):
    return [bytes.fromhex(s)[::-1] for s in
            re.findall(r"0x([0-9a-f]+)", (LEAN / name).read_text())]


def apply(state, sites):
    return bytes(state[i] for i in sites)


def run(state, word, moves):
    for m in word:
        if m not in range(16):
            raise ValueError("invalid move index")
        state = apply(state, moves[m])
    return state


def frame_prefixes():
    """Relabel each goal to solved. Relabeling commutes with every site move."""
    solved, *rows = tables("Data.lean")
    moves = rows[:16]
    goals = [apply(solved, p) for p in rows[16:]]
    if (len(goals) != 12 or len(set(goals)) != 12 or goals[0] != solved
            or any(sorted(p) != list(range(60)) for p in rows)):
        raise ValueError("invalid frame or move tables")
    text = (LEAN / "Frames.lean").read_text()
    words = {0: []}
    for i, word in re.findall(r"\| (\d+) => (\[[^\]]*\])", text):
        words[int(i)] = ast.literal_eval(word)
    if set(words) != set(range(12)):
        raise ValueError("missing frame witnesses")
    for i, goal in enumerate(goals):
        if run(solved, words[i], moves) != goal:
            raise ValueError(f"frame {i} witness failed")
    prefixes = []
    for goal in goals:
        rename = dict(zip(goal, solved))
        if (set(rename) != set(solved) or set(rename.values()) != set(solved)
                or bytes(rename[x] for x in goal) != solved):
            raise ValueError("goal is not a bijective relabeling")
        # Start at rename(solved) and then replay the original scramble.
        # Inverting a witness word alone would need extra care with repeated colors.
        prefixes.append(words[goals.index(bytes(rename[x] for x in solved))])
    return solved, moves, goals, prefixes


def frame_classes(state, moves, goals):
    """Orbit of the start and a goal under checked move automorphisms."""
    data = tables("Generators.lean")
    if len(data) != 24:
        raise ValueError("unexpected generator table")
    generators = list(zip(data[:6], data[6:12], data[12:18], data[18:]))
    for sites, colors, turn, frame in generators:
        for p, size in zip((sites, colors, turn, frame), (60, 60, 16, 12)):
            if sorted(p) != list(range(size)):
                raise ValueError("non-bijective generator")
        for i, move in enumerate(moves):
            if apply(move, sites) != apply(sites, moves[turn[i]]):
                raise ValueError("generator does not preserve turns")
        for i, goal in enumerate(goals):
            if apply(colors, apply(goal, sites)) != goals[frame[i]]:
                raise ValueError("generator does not preserve goals")
    remaining = set(range(12))
    while remaining:
        stack = [(state, min(remaining))]
        seen = set(stack)
        while stack:
            s, i = stack.pop()
            for sites, colors, _, frame in generators:
                pair = (apply(colors, apply(s, sites)), frame[i])
                if pair not in seen:
                    seen.add(pair)
                    stack.append(pair)
        group = sorted(i for s, i in seen if s == state)
        remaining.difference_update(group)
        yield group


def cases(scramble, through, reduce):
    solved, moves, goals, prefixes = frame_prefixes()
    word = [MOVES.index(m) for m in scramble.split()]
    state = run(solved, word, moves)
    groups = frame_classes(state, moves, goals) if reduce else [[i] for i in range(12)]
    for group in groups:
        name = "frames_" + "_".join(map(str, group))
        alg = " ".join(MOVES[m] for m in prefixes[group[0]] + word)
        yield name, alg, through


def check_report(path, expected):
    """Check complete row coverage from a fresh unassumed legacy run."""
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    results = [r for r in rows if "name" in r]
    if (len(results) != len(expected) or len(rows) != len(expected) + 2
            or "proof_report" not in rows[0] or "summary" not in rows[-1]):
        raise ValueError("missing or extra records")
    header = rows[0]["proof_report"]
    if (header.get("search_start_depth") != 0 or header.get("bounded_benchmark") is not False
            or header.get("assumed_no_solution_through") != -1
            or header.get("case_count") != len(expected)
            or header.get("all_case_count") != len(expected)):
        raise ValueError("requires a full run without assumptions or benchmark limits")
    by_name = {r["name"]: r for r in results}
    for name, alg, depth in expected:
        row = by_name.get(name, {})
        if (row.get("goal_mode") != "fixed" or row.get("status") != "ok"
                or row.get("scramble") != alg or row.get("max_depth") != depth
                or row.get("expect_no_solution_through") != depth
                or row.get("proved_no_solution_through") != depth
                or row.get("found") is not False or row.get("search_start_depth") != 0
                or row.get("resumed") is not False or row.get("partial")
                or len(row.get("nodes_by_depth", [])) != depth + 1):
            raise ValueError(f"missing or inconclusive result for {name}")
    summaries = [r["summary"] for r in rows if "summary" in r]
    if (len(summaries) != 1 or summaries[0].get("passed") != len(expected)
            or summaries[0].get("total") != len(expected)
            or summaries[0].get("partial") != 0 or summaries[0].get("failed") != 0):
        raise ValueError("incomplete run summary")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scramble", required=True, help="native move names")
    parser.add_argument("--through", type=int, required=True)
    parser.add_argument("--reduce", action="store_true", help="merge equivalent goals")
    parser.add_argument("--check", type=Path, help="verify JSONL coverage instead of emitting cases")
    args = parser.parse_args()
    if args.through < 0:
        parser.error("negative depth")
    expected = list(cases(args.scramble, args.through, args.reduce))
    if args.check:
        check_report(args.check, expected)
        print(f"Report covers 12 frames through {args.through} in {len(expected)} cases.")
    else:
        print("# name|max_depth|expect_depth|expect_no_solution_through|scramble")
        for name, alg, depth in expected:
            print(f"{name}|{depth}||{depth}|{alg}")
