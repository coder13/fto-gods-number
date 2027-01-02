# Family 5 and projected sharing control

    d=results/global-reverse3/dense15
    q=$d/repair1
    python3 -B global_checker_panel_family.py /tmp/verify5 $d/added.tsv.gz $d/body3/direct3.tsv $d/repair7/added.tsv $q/p{1,2,3}/hits.tsv $q/refill.tsv $d/repair5/r{1,2,3}.tsv
    cmp /tmp/verify5/body5.txt.gz $d/repair5/body5.txt.gz
    python3 -B global_checker_shared120.py /tmp/share120
    cd ../../lean
    lake env lean -j1 /tmp/verify5/Body5.lean

All 11,520 rows certified via GlobalFamily.family, standard axioms only.
Solver global_checker_nearest_repair.py on start.tsv and then previous
.left files, one worker, prebuilt tables, nominal budgets 1500/4500/12000
ms. Solved 9/19, 7/10, 3/3 in 20.436, 32.548 and 12.501 s including
startup and replay. Ledger generation and other imports separate.
Kernel check 6.935s with compiled imports. 101 remaining in other bodies.

The independent sharing control uses only the earlier 92,040 witnesses.
Strip four moves, retain one tail per full intermediate state. Search
34,752 normalized length-four prefixes from 120 gaps and ten planted
controls. Exact body lookup then corner match, with all returned paths
checked on both models. Sharing the body probe across corners cuts
4,517,760 probes to 173,760. Both execute 596,786 corner lookups and
find exactly the ten controls. Mean scan 2.060 vs 0.365 s (ABBA).
Common load and setup 6.144 s. Overall single-use estimate 8.20 vs
6.51 s. No fresh solves or general solver throughput claim.
