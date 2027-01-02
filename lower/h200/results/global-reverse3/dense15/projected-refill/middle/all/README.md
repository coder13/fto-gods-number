# Full alternative opening pool at 809 fixed cuts

From lower/h200 with D the external directed-validation directory, C the
coordinator outputs, and W a scratch directory:

    c++ -O3 -std=c++17 global_checker_refill_scan.cpp -o "$W/scan"
    python3 -B global_checker_middle.py "$D" "$W/full.tsv" "$W/scan" --all --expand
    python3 -B global_checker_middle_contacts.py "$C/mixed-blocks-187.zip" "$C/heldout-blocks-188.zip"
    python3 -B global_checker_reverse3_proof.py "$W/full.tsv" "$W/Full.lean"
    lean -j1 "$W/Full.lean"

Subtract ../heads/union.tsv by first column from full.tsv to get delta.tsv.
Run python3 -B global_checker_middle_census.py "$D" "$W" with both files.

The 471266 additional normal eight-turn openings exclude the literal
original heads. They combine with the same 35 final choices and normal
3..7 middles from the earlier experiment. The raw product count is
24737560. Keeping one cheapest suffix per exact cut state reduces that
ceiling to 20914633 fixed-frame positions. Both interruption strata
were scanned. Of 3206 successful products, all are in the preferred
stratum, yielding 2779 distinct holes of the frozen dense mask. This is
only 0.036 percent of the 7766426 starting holes even before overlap.
The native finite count assumes the frozen tables and implementation.
No unrestricted exclusion follows.

After earlier local and external inventories 1796 remain, including
all 490 pilot gains. The further 1306 occupy 1304 bodies and close none.
census.jsonl recounts the exact missing bits of the pinned 532224000-byte
mask against the sorted sparse lists, then subtracts six external raw
inventories, the local replacement and middle receipts, the pilot and
finally this run. The last count 7398959 is scoped to those lists only.
It does not incorporate the separate completed panel or direct work.

576 paired symmetries give 288 distinct target edge images. None contact
the 81 possible B trit edges of any of the 19 or 29 archived blocks.
All blocks in each cut share its edge set. This also excludes any other
B block on those six edge sets, conditional on that membership.

Local stage sum 10.78 s excluding builds, prior data and separate census.
Lean 4.37.1 verified all 1796 concrete states in 1.35 s using propext,
Classical.choice and Quot.sound. No global novelty claimed.
