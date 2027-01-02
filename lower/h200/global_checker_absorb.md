# Absorbing the first setup turn

For the restricted language H* a? H* followed by arbitrary setup moves,
choose a representation with minimum setup length d ≤ 12. Write its
physical endpoint as z followed by the setup, where z is a coloured
endpoint of H* a? H* at budget l = 23−d. A shortest nonempty setup starts
with a move a outside H. The inverse setup convention in the existing
trim census counts the corresponding normal words ending outside H.

Three disjoint sets of z can be excluded for this first move:

* H at radius l. Append a to the suffix as the single interruption.
* H at radius l−1 followed by a.
* H at radius l−1 followed by inverse(a).

In the last two cases, combine the two adjacent turns on the same face.
The resulting suffix costs at most l+1, reducing setup length by one.
The physical identities for these combinations are kernel checked in
`Fto.Lower.InterruptAbsorb`.

The native census enumerates the full 933,120-element subgroup for each
side. Its solved-colour orbit is injective and disjoint from its right
translate by each opposite move. The two translates by a and inverse(a)
are disjoint as well: multiply an alleged intersection on the right by
inverse(a), then use the order-three identity. The three exclusions
therefore remove at least |H_l| + 2|H_(l−1)| coloured endpoints per
nonempty setup word. This uses the fixed solved orientation and the
native distance histogram. Different setup words may still overlap.

The previous trimmed capacity bound was 4.4515344 times the
rotation-normalized population. This cut reduces it to 4.4489895.
The improvement is too small to reject the language. It gives no new
solved positions or unrestricted diameter bound.

Reproduce from the repository root:

```sh
python3 -B lower/h200/global_checker_absorb_bound.py
python3 -B lower/h200/global_checker_absorb_bound.py --recheck-native
(cd lean && lake build Fto.Lower.InterruptAbsorb)
```

The second command rebuilds the physical subgroup census. The first uses
the frozen native report and checks both orientations against exhaustive
small-budget controls. The larger capacity bounds and counting argument
remain computational.
