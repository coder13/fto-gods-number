# Priced eight-run physical generator

EightRunPriced.lean certifies a family with an explicit board schedule.
The first A word has length 11 and zero trit. The middle is six
alternating single turns B/A/B/A/B/A. The final B word has length 4
and fixed trit e, which may be nonzero. The displayed cost is exactly
21, with eight nonempty alternating board runs. This is a word cost,
not a proof of shortest distance or irreducibility.

The head and middle parameters retain physical centre and edge
signatures respectively. The tail retains a labelled corner action.
The theorem injective proves distinct full physical endpoints for the
product at each fixed e. The theorem priced_bound proves legality and
within 21. The theorem eight_blocks links the actual replay to the
eight nonempty blocks, and block_prices identifies their charges.
The theorem realized gives an explicit nonempty control.

PricedTritTail.lean proves that equal-trit B words agree on the edge
and selected centre projections on every state. It provides cancellation
of these projections and a general fixed-trit product theorem for
11+6+4. Different trit fibres can overlap. The full product does not
have a computed intersection with the named slices. It does not
establish whole-slice supply or global coverage.

Build imports serially with Lean 4.37.1, with the directory containing
their .olean files and lean/.lake/build/lib/lean on LEAN_PATH. Run
lean -j1 -o /tmp/EightRunPriced.olean upper/construct23/EightRunPriced.lean
after building PricedTritTail.lean and LongHead21Product.lean.

The target_match theorem gives an exact endpoint test using a
reference word of the chosen trit. target_heads_unique recovers the
middle and head signatures from the normalized target. The reference
word is used only for coordinate normalization.
