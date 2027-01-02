"""Generate standalone Lean modules that share packed corner-orbit proofs.

Build Fto.Lower.OrbitMulti in lean first. From the repository root run

    python3 -B lower/h200/orbit_multi.py feed.tsv OUT
    cd OUT
    export LEAN_PATH="$PWD:$REPO/lean/.lake/build/lib/lean"
    while read -r m; do
        p=${m//.//}
        lean -j1 -o "$p.olean" "$p.lean" || exit 1
    done < modules.txt

Use Bash for the loop and set REPO to an absolute path. The input TSV has a
header id, path, body (native 36-byte body hex), with paths relative to the
TSV. Optional sha256 is the digest of the compressed FTO1 file. Each line of
index.tsv identifies the exact Lean base constant and theorem for that body.

Generation alone proves nothing. The kernel checks every retained word on
all 60 sites. The generator uses just the first edge to predict the final
frame. Non-representative ledger words are intentionally unused. Input
disjointness, counts and matching the selected catalogue are separate checks.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
import gzip
from hashlib import sha256
import json
from operator import itemgetter
from pathlib import Path

from emit_orbit_batch import actions, packed, plan
from model import corner_tree, frames, moves, require, solved
from run import parse

SETTINGS = """open Fto Fto.Fibre Fto.Sliced Fto.Lower.OrbitBatch Fto.Lower.OrbitMulti
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000"""
FIELDS = ('id', 'body', 'sha256', 'plan', 'module', 'base', 'theorem', 'representatives')
FRAME = {f[24]: i for i, f in enumerate(frames)}


def emit_plan(path, name, cs, acts):
    """Route the representatives using the supplied ordered list of actions."""
    maps = [(itemgetter(*p[:24]), c + bytes(196)) for p, c, _ in acts]

    def image(x, pull, color):
        return bytes(pull(x)).translate(color)

    reps = [i for i, x in enumerate(cs) if all(x <= image(x, *g) for g in maps)]
    n = len(reps)
    require(n * len(acts) <= 16384, 'network capacity')
    slots = {image(cs[i], *g): n*u+j for u, g in enumerate(maps) for j, i in enumerate(reps)}
    require(set(slots) == set(cs), 'incomplete orbit routing')
    with path.open('x') as out, redirect_stdout(out):
        print(f"""import Fto.Lower.OrbitMulti
namespace {name}
{SETTINGS}
def acts : List Action := {[g for _, _, g in acts]}
def reps : Rows""")
        for p, col in enumerate(zip(*(cs[i] for i in reps))):
            print(f'  | {p} => {packed(col)}')
        print('  | _ => 0')
        plan([slots[x] for x in cs])
        print(f"""theorem valid : Small {n} reps := by unfold Small; decide +kernel
theorem covers : Routed {n} reps acts networkPlan := by unfold Routed; decide +kernel
def spec : Plan := ⟨{n}, reps, acts, valid, networkPlan, covers⟩
end {name}""")
    return reps


def frame(body, word):
    pos = 24
    for m in reversed(word):
        pos = moves[m][pos]
    return FRAME[body[pos-24]]


def emit_body(base, name, reps, body, lines, digest):
    words = [bytes(parse(lines[i])) for i in reps]
    require(max(map(len, words)) <= 23, 'word exceeds 23 moves')
    ends = packed(frame(body, w) for w in words)
    cols = ',\n  '.join(packed(col) for col in zip(*(w.ljust(23, b'\xff') for w in words)))
    return f"""
-- Compressed ledger SHA256 {digest}.
namespace {base}
def base : State := readSite {packed(solved[:24]+body)}
private def words : List Nat := [
  {cols}]
private def ends : Nat := {ends}
private theorem fixed : Stable base {name}.acts := by unfold Stable; decide +kernel
private theorem replay : good ({name}.spec.batch base ends words) = true := by decide +kernel
theorem covered {{s : State}} (hs : legal s) (hb : sameBase s base) : within s 23 :=
  {name}.spec.complete base ends words (by decide +kernel) fixed (by decide +kernel) replay hs hb
#print axioms covered
end {base}
"""


def read_feed(path):
    path = Path(path)
    with path.open(newline='') as file:
        rows = csv.DictReader(file, delimiter='\t')
        require({'id','path','body'} <= set(rows.fieldnames or []), 'expected TSV id, path, body')
        for row in rows:
            data = (path.parent / row['path']).read_bytes()
            if row.get('sha256'):
                require(sha256(data).hexdigest() == row['sha256'], 'wrong digest for '+row['id'])
            yield row['id'], data, bytes.fromhex(row['body'])


def emit(rows, out, group_size=8):
    """rows yields (id, compressed_bytes[, expected_body_bytes])."""
    out = Path(out)
    require(group_size > 0, 'invalid group size')
    require(len(FRAME) == 12, 'first edge must identify a unique frame')
    directory = out / 'OrbitFeed'
    directory.mkdir(parents=True, exist_ok=False)
    paths = [out / f for f in ('index.tsv', 'modules.txt', 'summary.json')]
    require(not any(p.exists() for p in paths), 'output metadata already present')
    cs = sorted(corner_tree())
    plans, pending = {}, defaultdict(list)
    ids, bodies = set(), set()
    groups, index = [], []
    counts = Counter()

    def flush(name):
        records = pending.pop(name)
        module = f'OrbitFeed.Group{len(groups):04d}'
        groups.append(module)
        with (out / (module.replace('.', '/') + '.lean')).open('x') as file:
            print(f'import {name}\n{SETTINGS}', file=file)
            for entry, source in records:
                entry['module'] = module
                file.write(source)

    for j, row in enumerate(rows):
        require(len(row) in (2, 3), 'expected id, bytes and optional body')
        ident, data = str(row[0]), row[1]
        require(ident and ident not in ids and not set(ident) & set('\t\r\n'), 'invalid or repeated id')
        ids.add(ident)
        header, *lines = gzip.decompress(data).decode('ascii').splitlines()
        version, hex_body = header.split()
        body = bytes.fromhex(hex_body)
        require(version == 'FTO1' and len(body) == 36 and len(lines) == 11520, 'bad ledger '+ident)
        require(len(row) == 2 or row[2] == body, 'wrong body for '+ident)
        require(body not in bodies, 'duplicate native body '+ident)
        bodies.add(body)
        acts = actions(body)
        stabilizer = tuple(g for _, _, g in acts)
        if stabilizer not in plans:
            tag = f'Plan{len(plans):03d}'
            name = 'OrbitFeed.' + tag
            reps = emit_plan(directory / (tag+'.lean'), name, cs, acts)
            plans[stabilizer] = name, reps
        name, reps = plans[stabilizer]
        base = f'OrbitFeed.B{j:04d}'
        digest = sha256(data).hexdigest()
        entry = dict(id=ident, body=body.hex(), sha256=digest, plan=name, base=base+'.base',
                     theorem=base+'.covered', representatives=len(reps))
        index.append(entry)
        counts[name] += 1
        pending[name].append((entry, emit_body(base, name, reps, body, lines, digest)))
        if len(pending[name]) == group_size:
            flush(name)

    require(index, 'empty ledger feed')
    for name in sorted(pending):
        flush(name)
    modules = [name for name, _ in plans.values()] + groups
    summary = dict(families=len(index), plans=len(plans), groups=len(groups),
                   representative_words=sum(r['representatives'] for r in index),
                   uncompressed_words=11520*len(index), families_per_plan=dict(counts))
    with paths[0].open('x', newline='') as file:
        writer = csv.DictWriter(file, FIELDS, delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(index)
    with paths[1].open('x') as file:
        file.write('\n'.join(modules)+'\n')
    with paths[2].open('x') as file:
        print(json.dumps(summary, indent=2), file=file)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('feed', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--group-size', type=int, default=8)
    args = parser.parse_args()
    print(json.dumps(emit(read_feed(args.feed), args.out, args.group_size), indent=2))
