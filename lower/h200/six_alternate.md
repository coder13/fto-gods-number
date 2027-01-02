# Order-six targets from threefold rotation

From the repository root run `python3 -B lower/h200/six_alternate.py` with
a C++17 compiler. The script rebuilds the queue and search in local memory.
It creates `six_alternate.tsv.gz` only if missing. Otherwise it checks the
existing archive by replaying both sets of words in the native and physical
models and comparing case IDs and per-case lengths. A different equal-length
word may win a tie on a different C++ standard library. The original archive
SHA256 is `fe0e5c8107bf88120ec044fa55aece31ac6c95deae58d2a4647289b6618d65e4`.

For the chosen threefold rotation P, two short words X and Y with equal
conjugates X⁻¹ P X and Y⁻¹ P Y give a move block X Y⁻¹ commuting with P.
Enumerate normal words of length at most six, use a hash to locate candidate
pairs and verify commutation on all 60 sites. Keep one shortest observed
word per permutation and include inverses, the identity and fixed turns.
Try products of two blocks with at most 23 turns in total. Match against
the complete symmetry images of the 11,876 targets, transport the word
back to the requested representative and invert it for replay.

The run tested 19,746,265 pairs of 5,011 blocks. All 254 distinct hits
replayed successfully. None overlapped the 84 pilot hits. Eight overlapped
the initial 77-row `six_pairs.tsv.gz`, leaving 246 additions relative to
those two archives. Deduplicate by case ID before combining other sources.
No missing word or reported length establishes a lower bound.
