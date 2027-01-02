# What a family covers

The worker fixes all edges and both centre orbits. It searches for
corner rows that reach any of twelve solved frames. A full positive
coverage result contains 11,520 rows. The fixed-corner accounting used
by the upper-bound census has 960 corner choices per base.

The raw fixed-frame base count in that accounting is

```text
(12! / 2) × (12! / (3!)⁴)² = 32,716,805,603,328,000,000
960 × bases = 31,408,133,379,194,880,000,000 positions
```

The twelve solved frames make worker batches overlap when expressed
in fixed-corner coordinates. Dividing the position total by 11,520
gives 2,726,400,466,944,000,000 ideal nonoverlapping batches. This is
an accounting comparison, not an enumerated symmetry quotient or a
claim that a partition into such batches has been constructed.

The indexed catalogue has 1,438 selected families. At the pilot
handoff, 81 had full supplied solutions and 1,357 remained in the
screening queue. These specially symmetric bases do not cover the
whole puzzle. The queue is in `results/pilot24/queue.tsv`.

An A40 depth-22 screen has recently closed selected families in about
4–8 minutes each, with shared setup and positive pilot seeds. At
those rates, 1,357 such screens would take roughly 90–181 hours.
Full depth-23 searches can take approximately 60–100 minutes per
family. These are measured-rate extrapolations, not a bound on runtime.

To prove an upper bound of 23, every legal position must have a
solution within 23 turns, directly or through a proved covering
argument. To prove a lower bound of 24, one legal position needs a
certified exhaustive exclusion of all solutions through 23. Finding
only a 24-turn word gives an upper bound for that position.
