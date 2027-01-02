# Remaining forward prices after 0 3 6 4 7 8 1 2

    python3 -B global_checker_reverse3.py /tmp/b59af039.tsv --batch 59abcdef
    python3 -B global_checker_eight_prices.py /tmp/b59af039.tsv

35.57s projection including compile and coordinate checking, 8.94s
separate preflight including compile. Reusable per-first-move inputs
here have uncompressed SHA256 in prices.json. All directions forward,
same 63142750a89b fixed edge and solved inactive palette. All eight
nonempty. 14,353 routes, 386,361 allocations, 66,919 over budget,
8,657,922,125 products, 92,277,000 probes. Ascending probe order
f b 5 e a 9 d c. Price is not a prediction of unique additions.

Use the eight-merge12 commands, decompressing f.tsv.gz and b.tsv.gz
as projected inputs in that order, with predecessors 2 and f. The
union and replay commands remain unchanged. Reconcile via

    python3 -B global_checker_eight_merge.py results/global-reverse3/eight-mergefb 0 3 6 4 7 8 1 2 f b inv3

The measured probes and products matched prices exactly. Both forward
increments passed packed Lean checks (propext, Classical.choice,
Quot.sound). Native combined accounting additionally compares against
the frozen 1967 holes in eight-merge12, so inv3 is credited first here.

| First | Panel s | Forward gain | Combined gain | Combined per second | Zero-gain bodies |
|---|---:|---:|---:|---:|---:|
| f | 6.64 | 188 | 171 | 25.75 | 0/8 |
| b | 7.65 | 178 | 158 | 20.65 | 0/8 |

Panel includes compile and dual replay, excluding imports, prior loading,
preflight, projection, final union and Lean. Charging the full eight-way
projection and preflight solely to these two yields 329 / 58.80 = 5.60
positions/s before final union and Lean. Combined gaps 1638. No completed
body or claim of novelty beyond this inventory.
