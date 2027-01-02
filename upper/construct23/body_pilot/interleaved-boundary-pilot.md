# Boundary rewrite pilot

The frozen 269 supplemental states in `near-wave195/supplemental/` were
screened with the same 190 source families, indexed receipts through wave 195,
and entrances of at most four turns. The baseline found 93 states in 5.792 s.
Allowing commuting reductions and replacing any suffix of the entrance plus
a prefix of the solution with a radius-four equivalent also found 93 states
in 6.840 s. Both sets of full-state IDs agree. The extended search added zero
states on this panel, so it is disabled by default. Times are single local runs.

This tests boundary edits on a previously selected panel. It does not test
all checkerboard schedules or establish a distance lower bound. Direct solves
for the remaining 176 states are excluded from both timings.

The baseline and extended commands use fresh copies of the panel's
`plan.json` and `targets.tsv` in separate directories. From the repo root run
`python3 -B upper/construct23/body_pilot/near_prefill.py PANEL 190 --indexed --depth 4`
and append `--commuting --windows` for the extended run. Each run writes its
own `prefill-indexed.tsv` and provenance file.
