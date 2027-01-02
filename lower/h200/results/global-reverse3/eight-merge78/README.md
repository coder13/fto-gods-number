# Directed openings 7, 8 and reciprocal 3

From lower/h200 run

    python3 -B global_checker_reverse3.py /tmp/b78.tsv --batch 78
    for m in 7 8; do
      awk -v m=$m 'substr($4,1,1)==m' /tmp/b78.tsv > /tmp/b$m.tsv
      python3 -B global_checker_reverse3.py /tmp/one$m.tsv --first $m --seven
      cmp /tmp/b$m.tsv /tmp/one$m.tsv
      python3 -B global_checker_eight_panel.py /tmp/b$m.tsv /tmp/h$m.tsv
    done
    python3 -B global_checker_reverse3.py /tmp/i3.tsv --first 3 --seven --inverse
    python3 -B global_checker_eight_panel.py /tmp/i3.tsv /tmp/hi3.tsv --inverse
    python3 -B global_checker_eight_union.py 7 4 /tmp/b7.tsv /tmp/h7.tsv
    python3 -B global_checker_eight_union.py 8 7 /tmp/b8.tsv /tmp/h8.tsv
    python3 -B global_checker_eight_union.py inv3 4 /tmp/i3.tsv /tmp/hi3.tsv
    python3 -B global_checker_eight_merge.py results/global-reverse3/eight-merge78 0 3 6 4 7 8 inv3

The batch builds one reverse filter and traverses the reverse paths once
more for all matches. It enforces the first seam before expansion. Eight
hex digits fit unsigned 32 bits, including leading zero via padded decode.
Rows for 7 and 8 were byte identical to separate builds (1613 and 2282).
Batch 15.30s vs 10.83+9.09s, including compiler invocations. Single CPU
trial, not a guarantee. Both panel preflight counts matched actual probes.

| Slice | Projection seconds | Probes | Panel seconds | Gross | Net in branch |
|---|---:|---:|---:|---:|---:|
|7|shared|10426725|6.00|632|393|
|8|shared|14370458|7.68|897|453|
|inv3|9.23|11348103|8.90|708|384|

Panel timings exclude prior loading, preflight, union and Lean. Each
added.tsv.gz passed dual replay and separate packed Lean checks as in
eight0 (standard axioms only). Native combined counts.tsv.gz columns
are slice, gross vs 6481, net, remaining. Of 384 inverse hits beyond
the 3886-gap baseline, 98 also occur in the two forward additions.
Forward chain has 3040 left, combined 2754. No full bodies.
