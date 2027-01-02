# Recovering FTO positions from an unnamed template

A [projected hit](global-template.md) says that the edges and the two
partitions of centre sites can reach a goal. It leaves 24 × 24 possible
colour assignments and 11,520 corner rows per assignment. We can recover
all the successful rows for a fixed prefix without trying those 6,635,520
possibilities separately.

## Recover the colour assignment and corners together

A finish determines which starting edge reaches site 24. Among the 12
solved frames exactly one matches that edge. Apply the inverse of the
entire solution to that frame. This fixes all 60 starting entries. Check
the full edge permutation, then read off the two colour permutations from
one site per colour and check every other occurrence. Each finish gives
one positive result. Several finishes can give the same starting state.

For each solution we also keep its inverse result. For a solution w
ending at rotation R, apply w to solved and then apply the site action
R⁻¹. The resulting state is solved by undoing w with moves renamed by R⁻¹.
This construction depends on the solution. Taking just one solution for
each starting state can lose other inverse states.

## Index all finishes through nine moves

The [direct index](family_wave_routes.cpp) works backwards from the solved
template. It shares the edge representatives and partition permutations
of the projection. The incoming edge gives a move and a change of frame.
Prepend the inverse move to each shorter finish. Transport the entire
sequence into the new frame and retain the images under the destination
template stabilizer. Deduplicate identical pairs of template and sequence.

In a normal sequence a maximal run on one axis is a single turn or two
opposite faces in increasing order. Any longer run would repeat a face.
An axis permutation can exchange the order of an opposite pair. Sort
each such pair again after applying a symmetry, including when returning
to the caller's coordinates. The inverse symmetry followed by sorting
recovers the original normal sequence. We allow a non-normal boundary
between the supplied prefix and the finish and record a flag for it.

A partition pair fits in 28 bits. Nine turns use the remaining 36 bits of
a 64-bit record. Through eight turns we use the spare four bits to store
length. Two sorted ranges per edge suffice for all budgets. All lengths
are retained, including longer finishes of templates already seen.

For an additional check, a template with stabilizer size h represents
48/h images after factoring out goal rotations. Weight each stored
sequence by that factor. The totals match independent normal-sequence
counts at every length 0–9. At nine moves 261,493,062 records represent
12,550,754,304 sequences. The count alone cannot check correct assignment
of sequences to keys.

## Independent checks

* The [meet-in-the-middle search](family_wave_names.cpp) matches normalized
  edges and centre equality patterns. Reverse splits of four and five
  agree with the direct table on the 155 archived hits, 64 fresh proposals
  and 11 controls including a deliberate miss and an empty prefix.
* The [table walk](family_wave_lift.cpp) needs the projection only through
  depth eight. A radius-nine query can try the first turn explicitly.
  When remaining budget equals distance, an optional 16-bit mask keeps
  every downhill move, including ties under symmetries. At larger budgets
  all permitted moves remain available. Both walks and the direct table
  return identical sorted rows for the full trial.
* The fast replay checks both directions on 60 sites and 72 stickers in
  chunks of up to three moves. The benchmark repeats those checks one
  turn at a time. Python additionally replays the normalized inverses.
* Lean checks one positive solution per distinct archived forward and
  inverse start using `Fto.Sliced` and `decide +kernel`. The replay script
  checks the source digest and axiom list. These are finite positive
  certificates. Search completeness, the indexing algorithm and any
  lower bound remain outside these Lean theorems.

## Sampling

The archive contains selected positions. For a separate control, sample a
normal suffix uniformly from all lengths through nine combined, choose a
uniform goal frame, and undo the suffix. Randomly relabel both palettes
and prepend an independent uniform normal 14-turn prefix by running it
backwards. Each raw projected middle with M successful suffixes appears
M times in the suffix and frame product, since the frame is unique per
suffix. Accept with probability 1/M using a separate random stream.
This gives uniform raw middles conditional on a projection hit, assuming
the multiplicity enumeration is complete. It does not estimate the hit
rate. We retained 7,673 of 8,192 proposals.

| Input | Hits | Solutions | Distinct starts | Starts using shortest finishes only | Named bodies | Inverse starts |
|---|---:|---:|---:|---:|---:|---:|
| Archive | 155 | 959 | 305 | 204 | 251 | 310 |
| Fresh conditional | 7,673 | 8,122 | 7,963 | 7,843 | 7,923 | 7,963 |

Of the 959 archived solutions, 74 use the original colour names. Keeping
the first solution per forward start loses five inverse starts. Counts
here refer to raw states. No complete family is claimed from these hits.

## Cost on disjoint batches

On one local Mac CPU thread the [eight disjoint batches](results/family-wave/names-stream.json)
gave 61,443 fresh conditional hits and 65,343 solutions. We also
[reversed the batch and method order](results/family-wave/names-confirm.json).
Every method returned the same sorted records. Times include edge
canonicalization, all matching finishes and reconstruction. The last two
rows give additional independent checks of forward and inverse solutions.
The 72-sticker comparison uses the raw inverse. The archive audit separately
checks the normalized inverse. Disk I/O, table construction and the
generation of prefixes are outside the timed loops.

| Stage, summed over 8 batches | First run (ms) | Reverse order (ms) |
|---|---:|---:|
| Walk with downhill masks | 482.5 | 468.2 |
| Direct, two sorted ranges per edge | 441.1 | 452.2 |
| Direct, subdivided and prefetched | 182.5 | 204.2 |
| Replay in chunks of three on the last method | 116.8 | 114.3 |
| Replay one turn at a time on the last method | 219.5 | 209.9 |

The [faster directory](results/family-wave/names-radix.json) splits each
nine-turn edge bucket by the five highest partition bits and prefetches
the midpoint of the ranges 64 queries ahead. This reduces the cost of
random reads on fresh inputs. The route index takes 2,270,676,408 bytes
plus 53,361,668 bytes for that directory. These are payload sizes, excluding
the model, temporary allocations and output. Construction took 13.1–15.5
seconds after the common model was available. The masked walk used a
96,972,776-byte depth-eight file plus in-memory masks. Building that file
took 3.6 seconds and initializing the walk from it took about 3.5 seconds.
The independent [small trial](results/family-wave/names.json) also reports
compilation, shared-model cost and the temporary advantage of repeating
identical queries. Prefer the walk for short, one-off jobs.

With chunked verification, the faster directory processed about
193,000–205,000 projected hits per second. This measures one stage only.
A fixed prefix permutes oriented positions. Using the depth-nine volume
84,537,460,799,815,680 divided by 31,408,133,379,194,880,000,000 gives
an unconditional hit rate of about 0.000002692. Across 4,532,738,665,807,872
normal 14-turn prefixes the mean is 12.20 billion hits per uniformly
weighted root. Processing all those hits at the measured rate would take
16.5–17.6 CPU hours per root even with the prefix search free. This rules
out scaling this implementation by emitting every match. No A40
throughput or full-family completion rate follows from this measurement.

## Sharing orientations when the edges are free

[Lean](../../lean/Fto/Lower/FamilyWaveFrames.lean) checks twelve concrete
symmetries that change labels and leave all sites fixed. Each sends
solved to the corresponding frame. Relabelling commutes with every turn.
For any solution, replay its inverse once from solved. Applying those
twelve label maps produces exactly its possible starts. They all belong
to one symmetry orbit. The orbit can contain further images. If a body is fixed,
the same solution has at most one compatible start.

The [reconstruction control](family_wave_frames.cpp) compares all 12
frames on the unthinned proposal stream. It caches each inverse prefix
per query and composes it with each inverse suffix. All 1,550,112 rows
matched direct replay on 129,176 paths. [Four runs](results/family-wave/names-frames.txt)
gave about 800 ms replaying all frames separately, 71 ms replaying one
frame, 34 ms using three-turn tables, 28 ms also sharing prefixes and
about 19 ms extra to materialize the other orientations. These times
measure reconstruction alone on a path-weighted sample. They exclude
the independent model checks. The 12-frame saving applies only to
workloads otherwise replaying all twelve frames.

## Reproduction

Use the repository Lean toolchain and build `Fto.Sliced`,
`Fto.Lower.Batch` and `Fto.Symmetry` first. Run from
`lower/h200`. The first command only needs the archived receipts. The
remaining commands share one new scratch directory and use one CPU thread
for the search.

```sh
python3 -B family_wave_names.py results/family-wave --replay
d=../../data/family-wave/names-test
python3 -B family_wave_names.py "$d"
python3 -B family_wave_names.py "$d" --stream
python3 -B family_wave_names.py "$d" --radix
python3 -B family_wave_names.py "$d" --confirm
c++ -O3 -std=c++17 -march=native family_wave_frames.cpp -o "$d/frames"
"$d/frames" "$d/sample" "$d/sample.direct" < "$d/model-input"
"$d/frames" "$d/stream/proposal" "$d/stream/answers" < "$d/model-input"
(cd ../../lean && lake env lean Fto/Lower/FamilyWaveFrames.lean)
```

For new queries, run the built binary from that scratch directory.

```sh
cd "$d"
./radix physical batch1.tsv result1.tsv batch2.tsv result2.tsv < model-input
```

Use a new output path per batch. The input has five whitespace-separated
fields per query, as in [the archive](results/global-template-hits.tsv).
They are the native starting body, prefix, body after that prefix, remaining
turns (0–9), and projected minimum or −1 when unknown. A body is the last
36 bytes in native order, written in hex. A move is one hex digit. A dash
denotes the empty sequence. The prefix and remaining turns may total at
most 23. Supply legal FTO bodies. The executable checks the prefix action.

Each output row gives a zero-based query index, suffix, solved frame,
60-byte start state and a flag for whether the join between prefix and
suffix respects the normal ordering. The [stored archive · local file](../../docs/research/local-data.tsv#L103)
adds the zero-based permutation pair, normalized inverse start and inverse
solution. Permutations use lexicographic order in each palette with the
second palette varying fastest. The index is rebuilt once per invocation.
