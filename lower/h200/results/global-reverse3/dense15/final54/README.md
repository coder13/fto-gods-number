# Eight neighbouring families on 63142750a89b

From lower/h200 with Lean 4.37.1 and the compiled Fto modules on LEAN_PATH,
run bash results/global-reverse3/dense15/final54/replay.sh in a clean checkout.
It reconstructs all eight ledgers from earlier stages, checks the final
search partition and produces proof/PanelEight.lean. Alternatively decompress
PanelEight.lean.gz and run lean -j1 PanelEight.lean directly.

Fto.PanelEight.covered proves within 23 for legal states with any of these
eight bases. The eight concrete bases each have 11,520 corner rows.
Nine kernel axiom reports include only propext, Classical.choice and Quot.sound.

The starting 54 from repair8/left54.tsv split evenly between families 2 and 6.
Single-worker global_checker_nearest_repair.py with prebuilt tables used
1800/6000/18000/45000 ms caps on successive misses. Gains 36/12/4/2,
elapsed 61.521/86.944/69.725/28.071 seconds, total 246.261 s including
startups and retries. Solution lengths 21/22/23 occurred 1/15/38 times.
Separate reconstruction, replay and combined Lean check took 42.941 s.
This excludes prior bank construction, earlier repairs and table builds.
No full-region coverage or solution minimality claim.
