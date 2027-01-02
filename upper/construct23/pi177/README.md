# Pi177 repair certificates

The frozen input comes from Pi's `month177` experiment. Input hashes are
in `audit.json`. Each of 16 families has eight signed B-prefix cases,
each with all 16 reported residual ranks repaired. The 16 unprefixed
cases contribute eight additional receipts each. The selected 112 heads
are a subset of the 128 prefixed cases.

`pi177_certificates.py` checks the complete labelled action of each
raw and repaired word, the charged budget, the rank-to-checker-action
mapping using the original breadth-first generator order, and the
presence of every reported hole rank for each signed prefix. The
2,176 word equalities have costs 13:240, 14:1,904, 15:32.

The 16 files in `lean/` kernel-check the word equalities and budget
bounds. Their `covered` theorems transfer the repair to any starting
state already within n turns, at cost at most n plus the recorded
budget. They prove equality of full labelled actions. The Python checker
ties these words to Pi's rank and family metadata.

The original radius-eight union and its exact 16 holes per family were
checked by Pi and the coordinator. The Lean files do not prove that
the reported holes exhaust that union's complement. A full-block
certificate still needs that fact, the legal checkerboard factorization,
and the charged external prefix. The 112 selected heads' edge counts
and symmetry overlap remain separate obligations.

From the repository root:

```sh
python3 -B upper/construct23/pi177_certificates.py --output /tmp/pi177-audit.json --lean-dir /tmp/pi177-lean
PATH=/path/to/lean/bin:$PATH python3 -B upper/construct23/check_pi177_lean.py --output /tmp/pi177-lean-audit.json
```

The second command checks the generated sources against the frozen
input and runs the Lean kernel sequentially. Its recorded results are
in `lean-audit.json`.
