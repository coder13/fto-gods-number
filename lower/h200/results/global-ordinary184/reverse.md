# A fixed edge that defeats two interruptions on either side

Run from lower/h200 with Python 3.

    python3 -B global_checker_reverse039.py /tmp/reverse.tsv
    cmp /tmp/reverse.tsv results/global-ordinary184/reverse.tsv

Local runtime 8.70 seconds including controls. Native evidence only.

Start in any of 12 goal frames. Allow an arbitrary opening of at most six
turns, then unlimited B turns with up to two individual A turns interspersed.
The finishing side can also be switched per target. This is a restriction
on the form of the scramble from solved. It is not a limit on unrestricted
distance. The counts below assume the legal product of even edges, both
independent balanced centre palettes and 11,520 corner arrangements.

## Projected suffix

Keep the edge sites and the B-face centres. All moves preserve this union.
The B moves on these sites generate T of order 81, acting freely on edges.
Every element can be recovered by choosing a rotation of each of four edge
triples, with the corresponding centre rotation prescribed. For each
projected permutation or state choose the unique right T translate with
each edge triple minimum first. At most two A turns suffice to describe
T A T A T with signed A letters, since inverse pairs pad zero and two
identical turns pad one. Enumerating and quotienting the last T gives
37,396 distinct suffix representatives. The reversed construction gives
exactly the same set. With only zero or one intervening B move, there
are 19,225 representatives.

## Openings

The 12 pure frame relabellings act regularly on edge labels and commute
with moves. Normalize the first edge to label 24. Unpruned breadth first
enumeration agrees with the local opposite-turn grammar through five.
There are 275,401 normalized projected states. Strip trailing B turns
into T. This leaves at most 158,425 states ending in A or empty.
For an opening of six, the only extra case is a five-turn state followed
by A. Omit those already available through four, and those available
through four followed by the opposite B turn, since that move can commute
past the A. Remove outputs already available through five. This adds at
most 357,718 normalized states per axis, counting cross-axis repeats.

Multiply by 12 possible frames and 37,396 suffixes. The fixed B population
of 239,500,800 × 369,600 / 81 = 1,092,833,280,000 stripes therefore has
upper limits 71,093,535,600 through five (6.5055%) and 713,200,207,344
through six (65.2616%). No random sample enters these bounds.

## Switching sides

For fixed edge e = 63142750a89b (hex zero-based), undo each of 81 final
offsets and each suffix representative on e. Count normalized openings
having the resulting normalized edge. For any such opening, the frame is
forced by the edge, so each such match contributes at most one palette.
The sum with multiplicity is 186,115. The site involution with edge action
4567012389ab and paired relabelling fixes e, permutes the goal frames,
exchanges A and B turns and interchanges the palette sites. Thus the same
cap holds for the other side on the other palette. At least

    (369600 - 186115)^2 × 11520 = 387,840,904,992,000

fixed-frame positions on this one edge miss both architectures.
The code also checks e with solved centres. Undo every suffix and test
the untrimmed five-turn BFS with an optional extra A turn. No match.
The example is fixed by the swap and the test ignores corners, so this
holds for every corner assignment. No conclusion follows for other
openings, more interruptions, or unrestricted 23-turn solutions.

## Frozen sample

For five-turn openings the only projected hits among all 64 ordinary
draws are 37 and 42. A lookup stores all three choices of the first edge
triple's label to normalize to 24, followed by T normalization. Each
match is expanded and physically replayed. Twelve planted targets pass.
reverse.tsv contains draw, goal frame, opening, initial B trit index,
middle scramble, final B trit index. Trit digits use B=(3,4,7,6),
least significant first. These are projection hits only.
