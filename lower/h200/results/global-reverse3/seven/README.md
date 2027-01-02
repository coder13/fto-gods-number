# Move seven, original body only

Same 63142750a89b control and 3,121 state baseline as the parent directory.
A filter built from all reverse projected keys keeps only potential opening
matches, with a second reverse walk retaining every tie. The three bits
tested on lookup are the same ones set on insertion. Exact frame and trit
replay is still required. Only openings of length exactly seven ending A
are added. The older bank already supplied the shorter lengths. Recheck
with --first 0 or --first 3 instead of --seven to generate two slices by
the original independent fixed-start build. Their 149 and 74 projected
rows matched exactly and added 376 and 282 states (38 common).

    python3 -B global_checker_reverse3.py /tmp/all.tsv --seven
    python3 -B global_checker_reverse3.py /tmp/inverse.tsv --seven --inverse
    python3 -B global_checker_exit3.py /tmp/a.hit /tmp/all.tsv
    python3 -B global_checker_exit3.py /tmp/i.hit /tmp/inverse.tsv
    python3 -B global_checker_exit3_merge.py /tmp/union.tsv /tmp/a.hit /tmp/i.hit
    python3 -B global_checker_reverse3_proof.py /tmp/union.tsv /tmp/Seven3.lean

The join chooses inverse transport by the input filename containing
"inverse". Use the names above. Each direction includes eight projected
rows with two interruptions, the remainder have three. Counts include
the full tested opening range without conditioning on success.

| Direction | Routes | Products | Probes | Full hits before dedup | Direct | With paired images | Added vs six |
|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | 2068 | 7832809725 | 52469626 | 21269 | 7991 | 10412 | 2687 |
| Inverse | 1514 | 5611762103 | 37905224 | 13828 | 6427 | 9244 | 2406 |

2,075 new states were shared. The inverse direction adds 331 after
forward. Forward and inverse projection runs took about 8s each including
compilation, joins 10.81s and 8.29s excluding compilation. Separate
Lean kernel replay of 3,018 new solutions passed in 4.51s with propext,
Classical.choice and Quot.sound. Uncompressed union SHA256
4e3be1d0b7440d663b443844e2c2a27cbb7c87e5c038d19dba463e1206203825,
generated source 8eea2f16dbae5118bb495634031e094a6d34a457e5fce30f3945686dcfe07925.
The resulting 11,417/11,520 leaves 103 physical states, 54 stabilizer
representatives in remaining.txt. Native counts only. This does not
exclude other solutions or prove any new lower bound.
