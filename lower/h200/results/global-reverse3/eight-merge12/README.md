# Forward batch 12, appended after 78

From lower/h200, use the same native and Lean workflow as eight-merge78.

    python3 -B global_checker_reverse3.py /tmp/b12-039.tsv --batch 12
    prev=8
    for m in 1 2; do
      awk -v m=$m 'substr($4,1,1)==m' /tmp/b12-039.tsv >/tmp/b$m-039.tsv
      python3 -B global_checker_eight_panel.py /tmp/b$m-039.tsv /tmp/h$m.tsv
      python3 -B global_checker_eight_union.py $m $prev /tmp/b$m-039.tsv /tmp/h$m.tsv
      gzip -dc results/global-reverse3/eight$m/added.tsv.gz >/tmp/m$m-039.tsv
      python3 -B global_checker_reverse3_proof.py /tmp/m$m-039.tsv /tmp/M${m}039.lean
      (cd ../../lean && lake env lean -j1 /tmp/M${m}039.lean)
      prev=$m
    done
    python3 -B global_checker_eight_merge.py results/global-reverse3/eight-merge12 0 3 6 4 7 8 1 2 inv3

| First | Routes | Predicted and actual probes | Panel seconds | Gross | Forward gain |
|---|---:|---:|---:|---:|---:|
|1|2283|14046609|8.74|903|398|
|2|3199|22920832|11.16|1317|484|

Shared projection generation 14.84s, including compilation. Optional
preflight 1.00 and 1.37s with compiled counter. Panel includes compile,
native scans (6.29 and 7.60s), replay and export. Excludes imports,
prior loading, merge and kernel checks. Both forward increments passed
packed Lean with propext, Classical.choice and Quot.sound. Forward gaps
3040 to 2158. Inverse 3 adds 191 instead of 286 after reordering, hence
787 new vs combined previous complement. Native counts only, scoped
to the eight neighbouring bodies, no historical novelty claim.

Preparation comparison against dbb807b7 used a SHA256 stdin sink in
place of the join, with nine copies of the control. Combined job arrays
and serialized hashes matched, 3.93s to 0.62s in one trial. Additional
four-interruption controls matched 9963 forward jobs and 6885 inverse
jobs with per-frame starts. This measures preparation only.
