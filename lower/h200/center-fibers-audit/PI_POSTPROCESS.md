# Postprocessing the Pi panel

The frozen 192-target pilot has 189 verified solutions and three unknowns.
The baseline costs are 1 at 19, 3 at 20, 21 at 21, 48 at 22 and 116 at 23.

Repricing checkerboard runs over commuting cross-side shuffles gave no
shorter words. The implementation checks a planted cancellation and 40
short exhaustive shuffle controls. It preserves each side's move order.

A separate exact labelled meet-in-the-middle search replaces contiguous
windows of up to nine moves with shorter words. It found one improvement,
from 22 to 21 for `s6_n0_c7101`, using
`585fe40cfcafa1c971da0`. The resulting counts are 22 at exactly 21 and
47 at exactly 22. The 189 within 23 and the three unknowns are unchanged.
All results were dual-replayed. This is local shortening, with no claim of
global optimality or complete slice coverage.

From `lower/h200`, reproduce with

```sh
python3 -B center-fibers-audit/shorten_pi_trace.py
python3 -B center-fibers-audit/shorten_pi_windows.py
```

The nine-move window search takes roughly two minutes on the test Mac.
The input receipt SHA-256 is recorded in `pi-panel-receipts-source.json`.
