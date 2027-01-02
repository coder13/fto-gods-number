# Which inverse checks can be shared?

Run `python3 -B lower/h200/six_inverse_count.py` from the repository
root. These are global counts before subtracting completed evidence.
A body consists of edges and colored centers. All counts already
include the ordinary 576 symmetries.

| Scope | Body orbits | Full-state orbits |
|---|---:|---:|
| All | 56,800,010,473,823,856 | 654,336,112,126,691,174,304 |
| Monochromatic triples | 239,537,400 | 2,759,052,234,144 |
| Mixed | 56,800,010,234,286,456 | 654,336,109,367,638,940,160 |
| Monochromatic inverse-fixed | 362,180 | 130,530,180 |
| Monochromatic distinct inverse pairs | 119,587,610 | 1,379,460,851,982 |

When each solved triple still has a single color, reversing a labeled
lift gives the same inverse coloring for every lift. Inversion permutes
the legal corners bijectively. A complete verified body thus supplies
its entire inverse body after transport. Pairing cuts the body count
to **56,800,010,354,236,246**, a saving of about two per billion.
Canonical ordering of commuting opposite turns changes the word search
only. It yields no further state identifications.

## Mixed centers

For each palette form a 4×4 table T of multiplicities of current colors
within solved triples. All row and column sums are three. Inversion
transposes these tables and inverts the edge and corner permutations.
For the inverse coloring, each split triple has three or six orderings.
At least two triples split in a mixed palette. The count is divisible
by nine, even if parity halves it. As soon as a palette has no repeats
within any triple, its even count is 648, already greater than 48.

Every possible inverse of a given body shares the same edge row and
the same two tables. If the number of colorings exceeds 48 they cannot
be one orbit, since the edge stabilizer has order dividing 48. Otherwise
each palette has repeated entries somewhere, so any parity choice can
be corrected by exchanging identical entries. All colorings consistent
with the transposed tables occur. If they were one orbit, the subgroup
preserving both edge and tables would act transitively on this fiber.
Its order divides 48, impossible for a multiple of nine. Thus no mixed
body has a unique symmetry partner by unrestricted lift inversion.
This does not rule out extra information from actual witnesses.

## A conservative saving from grouped witnesses

There are 2,008 possible tables per palette. Keep exact edges and,
for a full-state group, exact corners. Replace only the centers by
their two tables. Inversion is well-defined on these groups.

| Grouped scope | Orbits | Inverse-fixed | Distinct inverse pairs |
|---|---:|---:|---:|
| Bodies | 1,676,537,310,176 | 139,581,008 | 838,198,864,584 |
| Full states | 19,313,651,454,842,496 | 53,761,628,096 | 9,656,798,846,607,200 |

For every distinct full-state group pair, solve one state on the
first side before starting the second side. Normalize the end frame,
invert the actual labeled permutation, and replay the corresponding
word on its identified partner in both models. This skips at least
one individual positive search on the opposite side in an all-positive
campaign. The guarantee is about 0.001476% of all individual searches,
including the monochromatic pairs. It does not skip an entire mixed
body or justify removing a group after one positive. Different corners
can map to different inverse bodies. A negative at a single arbitrary
member also cannot be transferred to every member.

## Counting checks

For each ordinary action, the program counts fixed points directly
and after inversion. Their sums divided by 576 give the orbit count
and the number of inverse-fixed orbits. On edges the twisted equation
x = a x⁻¹ b becomes (x b⁻¹)² = a b⁻¹. Count square roots of parity
equal to b by pairing equal-length cycles. The formula is tested on
both parities of every permutation up through seven symbols. The
program checks inversion normalizes all 576 actions on edges, each
center palette map and all 11,520 corner rows. For a grouped table,
the center action permutes rows and columns, optionally transposes
the table and possibly exchanges the palettes. For an exchange,
one table determines the other and must be fixed by the two-step map.
