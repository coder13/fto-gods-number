# Three mixed-body candidates

These were the three corner orbits still open at 528 of 1,536 depth-22
shards. They have sizes 1, 3 and 3. The solutions are upper bounds on the
individual distances. No failure of this selective solver proves absence.

From the full repository run

```sh
set -o pipefail
d=lower/h200/results/candidates
python3 -B lower/h200/short_witness.py "$d/targets24" "$d/solutions.tsv" --complete | cmp - "$d/scrambles.tsv"
```

The verifier builds the legal long scramble for each native corner key,
checks it against the recorded 72 stickers up to a puzzle rotation, then
solves the position in both representations. It rotates the endpoint
back to standard orientation and conjugates the inverse word to give a
playable scramble. Each line in scrambles.tsv contains the native key,
turn count and scramble. Reorient the resulting puzzle to compare with
the internal key.

The two 24-turn solutions came from the depth-13 entrance search capped
at three million trials per side and depth. For the singleton a depth-14
probe capped at thirty million found no 24-turn solution. A depth-13
probe at 25 also missed. The 26-turn probe found the displayed word.

## Later elimination

The third row of targets24 was subsequently solved in 22 turns.
The 24-turn sequence is retained as a valid historical scramble.
Replay the shorter word in the recorded orientation from the repo root.

```sh
d=lower/h200/results/candidates
python3 -B lower/h200/positive.py --verify "$d/targets24" "$d/solved22.tsv"
```

This eliminates the whole three-position orbit from consideration for ≥24.

The first (singleton) row also has a 23-turn solution from canonical
shard 164. Verify it using the command above with singleton23.tsv in
place of solved22.tsv. The earlier 26-turn word was not optimal.

## Resolution of the original family

The second representative also has a 23-turn solution, in group23.tsv.
It was found in canonical shard zero after the first 24 sampled shards.
This ended the search with positive coverage. No exhaustive negative
depth-23 result is claimed. The archive original23.tar.gz one directory
above contains the partial receipts, log and two final solutions.

The independently replayable union23.tsv.gz contains one actual word
per native corner, with the full 72 stickers of its physical start.
Verify the entire family without GPU or receipt files from a full checkout.

```sh
f=$(mktemp)
gzip -dc lower/h200/results/union23.tsv.gz > "$f"
python3 -B lower/h200/union_check.py "$f"
```

All 11,520 rows have solutions of length at most 23. Four supplied words
use 23 turns. These lengths alone do not prove optimality.
