# Mixed-edge checkerboard entries

The [physical permutation check](family_wave_mixed.cpp) reproduces the
[Global Search offsets](results/global-checker-mixed-offsets.json).
For two entries with budgets r and s, let d be their relative action in
the B subgroup. The pair fails to finish a block exactly when some x
has cost(x)>r and cost(dx)>s. Enumerating the two complements gives
the forbidden shifts d=y*x^-1.

| Budgets | Forbidden shifts | Of these with zero edge trits | Safe shifts |
|---|---:|---:|---:|
| 10,10 | 145 | 1 | 932,975 |
| 9,10 | 53,604 | 656 | 879,516 |
| 10,9 | 53,604 | 656 | 879,516 |

The check constructs the 933,120 full site permutations from the
corner and edge tables and uses exact permutation products. It verifies
the pair mass as well as the number of distinct forbidden shifts.

To use this in the grouped search, align each endpoint to a common
B-block representative and retain its full B action, including the
81-valued edge coordinate. Verify membership by comparing the actual
60-site permutations. For endpoints with actions a and b, compare
b*a^-1 to the forbidden set in the same orientation as the check.
The existing centre-only grouping is insufficient to establish this
membership by itself. No new completed families or positions are
credited from the offset counts alone.

Run the compiled program from the staged pipeline directory with model
and physical as arguments. Compile with a C++17 compiler and pthreads.
The implementation is a local control and has not been timed on a GPU.
