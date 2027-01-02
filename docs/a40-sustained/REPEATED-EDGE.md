# CPU repeated-edge ownership test

Two bounded comparisons tested whether a repeated edge can carry distinct
full states. Neither comparison measures novelty against the entire project
ledger. No GPU was rented for these tests.

| Test | Distinct A | Distinct B | Shared | B adds to A | Union |
|---|---:|---:|---:|---:|---:|
| Pilot, edge 151874 | 20,565,758 | 13,338,501 | 259,796 | 13,078,705 | 33,644,463 |
| Held-out, edge 228951 | 17,429,911 | 13,690,363 | 310,278 | 13,380,085 | 30,809,996 |

The pilot uses source 152382 followed by move 13 and source 368595 followed
by moves 9, 4. The held-out test uses source 309539 followed by move 9 and
source 260331 followed by moves 10, 3. The latter chooses the first eligible
shared free edge between rounds 1–13 and rounds 14–18, excluding the pilot
sources and edge. Selection does not use measured intersection yield.

Each generated token was replayed using scalar permutations and checked
against the packed state and transported state. This checked 42,691,581
pilot tokens and 38,754,031 held-out tokens. The routes have at most 15 turns
in the project model. Independent 60/72-sticker replay additionally passed
for 128 deterministic witnesses per test, covering 32 A-only keys, 32 shared
keys from both sides, and 32 B-only keys. The full-set category assignments
come from the sorted-key comparison.

## Ownership and resources

Transport each state to the same canonical edge. For a free edge the
stabilizer is trivial, so distinct (corner arrangement, center colors) keys
are distinct project states. The test shards by edge and uses a 64-bit key
with a 14-bit corner index in a 16-bit field and a 48-bit center word.
For nonfree edges, minimize the full key over the edge stabilizer before
deduplicating. Retain a witness and its length for each accepted key or use
a separately verified symbolic representation.

The timed pilot used 28.75 seconds wall, 29.09 seconds user and 0.28 seconds
system CPU, with 1,848,033,280 bytes peak RSS. Its two raw key vectors reserve
341,532,648 bytes. The held-out test took 27.05 seconds wall and peaked at
1,814,757,376 bytes RSS. The OS reported zero physical block transfers for
both timed runs, with cached inputs and small output logs. Full keys remained
in memory. This does not predict cold-storage or multi-shard I/O costs.

A bounded next test can merge up to four source lists on one fresh held-out
free edge, with at most 32 million tokens per list. Charge each sorted key
once, replay witnesses, and report the incremental yield of each list.
Four maximum-size raw vectors alone need 1,024,000,000 bytes before shared
tables, sorting overhead, and witnesses. The measured two-list runs suggest
roughly 40–75 seconds with full scalar replay on this machine. That estimate
has not been validated for four lists. A complete proof still needs global
ownership, nonfree edges, coverage of every remaining state, and costs for
closing the gaps.

## Reproduce

From the repository root

    cd a40-sustained
    c++ -O3 -std=c++17 -pthread repeated_edge_test.cpp -o repeated_edge_test
    ./repeated_edge_test model control repeated-edge-sources.tsv --full
    ./repeated_edge_test model control repeated-edge-sources.tsv --samples repeated-edge-witnesses.tsv
    python3 replay_repeated_edge.py
    python3 measure_repeated_edge.py --heldout
    ./repeated_edge_test model control repeated-edge-sources.tsv --heldout-samples repeated-edge-heldout-witnesses.tsv
    python3 replay_repeated_edge.py --heldout

The timed outputs are [pilot resources](repeated-edge-resources.json),
[held-out resources](repeated-edge-heldout-resources.json),
[pilot results](repeated-edge-measured.json), and
[held-out results](repeated-edge-heldout-measured.json). Independent replay
receipts are [pilot](repeated-edge-independent.json) and
[held-out](repeated-edge-heldout-independent.json).
