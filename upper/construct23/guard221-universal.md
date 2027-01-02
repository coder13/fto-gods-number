# Universal selective guard linkage

The current native plan is in coordinator `work/month/guard220`:

- `universal.json` SHA-256 `169c0f4e7677fb5de81a95240636e1b83fd3a8f0c957a9fba3c4041d15026555`
- `universal-routes.json` SHA-256 `13cad3a8f2bbac937c8689cb91076c7a3b8f57bfd5404f9456719450247ddede`
- `guard219/model.json` SHA-256 `1d19ee922f4e2a95ae758d72aecef4e19c6597dbf88db1f2533f5e59e673f2ca`

Each of the 15,400 partitions on either side has a ≤2-turn route to
a selected partition. There are 263 and 261 selected partitions.
The union requires 4,608,551,232 named pairs to have full-state
≤21 solutions. Either side alone suffices. Choosing side 1 reduces
this to 2,315,174,400 named pairs, with no separate 22- or 23-turn
target obligations. These are sufficient obligations, not solved counts.

`GuardSideCodec.idx_correct` checks the physical move pullbacks on
both 12-site sides. `check_sound` verifies packed source/target
color-equality patterns using an injective color rename.
`Guard221Universal.upper_of_bank` composes the checked routes with
the full-state target certificates. It requires source coverage,
word lengths, checked entries and a ≤21 solution for every legal
state in each selected target pattern. The physical checks do not
establish that last requirement.

`guard220/universal-side1.tsv` exports and replays all 15,400 native
side-1 routes. Its SHA-256 is
`84e9808a202fd6d616bf2b0f74d9ed0e4c878ab55031d55b176fa96ac49f6cc6`.
`GuardSideSample` kernel-checks the first 256 packed physical
routes, including zero-, one- and two-turn routes. It does not
kernel-check all 15,400 entries, the partition-index classification,
or the selected-target membership. The native export checks membership
and replays each route. No full-state ≤21 solution bank is supplied.

Reproduce the export with
`python3 -B guard220/export_universal.py MODEL_JSON UNIVERSAL_JSON ROUTES_JSON 1 guard220/universal-side1.tsv`.
Generate a bounded Lean slice with
`python3 -B guard220/emit_lean.py MODEL_JSON guard220/universal-side1.tsv GuardSideSample.lean 0 256`.
Compile with the project's Lean dependency path. Full kernel checking
was deferred after the bounded slice, which took about 9 seconds wall
including startup on the local machine. The native selection and full
coverage bridge remain explicit premises.

The earlier `guard220/entries.tsv` and its exporter concern the
variable-cost 142/139 selection. All 2,384 nonexceptional far-side
entries replay natively, but this earlier plan still needs the
22-turn and exceptional-fiber bounds. The universal plan supersedes it.
