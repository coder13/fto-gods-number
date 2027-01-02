# Costed center corrections with fixed corners and edges

This constructs a small reusable bank of physical words. Every word in the
final bank fixes all 24 corner sites and all 12 edge sites. It may change
centers on either side. For a full-state anchor with a verified path of length
`d`, a bank word of length `c` certifies any state obtained by applying that
word when `d+c <= 23`. Compare the complete resulting state, including both
center palettes. The same rule with `d+c <= 21` applies to the selected-set
obligation.

## Construction and measured scope

First construct a 3-cycle on one side's center sites while fixing every
center site on the other side. A conjugation search supplies all 440 possible
3-cycles on each side with exhibited words of length 10–18. The words fix
all edge sites but each moves 12 corner sites. They therefore cannot alone
serve as pure-center corrections.

Pair words with inverse corner actions, reduce adjacent turns of the same
face, and retain the nonidentity center actions with exhibited length at most
23. Close the short results under the 576 paired symmetries and inversion.
This gives 624 distinct full-site actions fixing every corner and edge site.
Their exhibited lengths are 21 for 48, 22 for 96 and 23 for 480. Of these,
512 have one center 3-cycle on each side and 112 have two disjoint 3-cycles
on one side. For example, `3234bca43c360189e1098` has length 21.
These are upper bounds on the cost of the displayed actions, not proofs
that shorter words do not exist.

The compiler checks every word as a 60-site permutation and replays it using
the independent 72-sticker geometry on the solved coloring. The paired
symmetries are checked to map each of the 16 turns to a turn. The full bank
and exhibited words are in `result.json`.

## Capacity and selected-set test

For a fixed target palette `z` on side 0, a bank action with side actions
`p0,p1` can only come from side-0 palette `z[inverse(p0)]`. Group the bank
by that source palette and count distinct `p1` actions in each group. The
largest group bounds the number of opposite palettes one free anchor can
supply. This deliberately ignores collisions between colors and ignores
the cost of reaching the anchor. Include the identity action as a free
alternative.

At cap 23, the maxima across the 24 named representatives range from 59 to
75. Thus even this optimistic bank needs at least 4,928–6,265 anchors per
fixed corner/edge configuration to cover all 369,600 opposite palettes.
The B03 exception removes one full state in slice 12 and is accounted for
in `profile.json`. At cap 21 the maxima are only 2–5. The per-slice figures
and full-state anchor lower bounds are also recorded there.

As a positive check, the profile enumerates every distinct state within two
moves of any goal and appends every affordable bank word. With additive cost
at most 23, this finds 36 distinct full states among the 24 literal named
side-0 representatives, at costs 22 or 23. It finds none at 21 and does not
cover B03. This is a small correction primitive. It cannot establish the
selected-set theorem by itself, and the counts make no global novelty claim.
The capacity bound concerns only this finite bank with fixed corners and
edges. It does not exclude longer or different physical words, or anchors
with differing corner/edge configurations combined with other corrections.

## Reproduce

From the repository root, with Python assertions enabled

```sh
d=lower/h200/center-fibers-audit/side-center-cycles
python3 -B "$d/compile_cycles.py" > /tmp/fto-side-center-cycles.json
cmp "$d/result.json" /tmp/fto-side-center-cycles.json
python3 -B "$d/profile_bank.py" > /tmp/fto-side-center-profile.json
cmp "$d/profile.json" /tmp/fto-side-center-profile.json
```

## Match a full-state target

`match_bank.py` tests a target against one anchor reached by a supplied
goal-to-anchor word. It compares all 60 sites, simplifies adjacent same-face
turns, and replays any returned witness. A miss applies only to that anchor
and this bank. For example

```sh
d=lower/h200/center-fibers-audit/side-center-cycles
target=$(python3 -B -c 'import sys,json; sys.path.insert(0,"lower/h200"); from model import frames,play; r=json.load(open("lower/h200/center-fibers-audit/side-center-cycles/result.json"))["pure_center_bank"][0]; print(play(frames[0],[int(c,16) for c in r["word"]]).hex())')
python3 -B "$d/match_bank.py" --frame 0 --anchor-word '' --target "$target" --cap 23
```

A target is a 120-hex-digit native state. Move indices are
single hexadecimal digits. The displayed target-to-goal word is a solution
to the supplied goal frame.
