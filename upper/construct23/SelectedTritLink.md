# Selected-trit physical linkage

`SelectedTritLink` extends `WeakSliceCore`. At the frozen head and
tail, the image of all B words with the control trit equals the image of
the 11,520 indexed corner cores. Each full endpoint has exactly one core.
The control is checked as a concrete member. This is equality of physical
states, including all 60 sites, rather than equality of the named slice
alone.

`replace_at` works at any bounded physical entrance with any common
suffix. `priced_route` charges the actual head and exit and at most eleven
B turns, in one frame, starting at a legal solved frame. The frozen
head/tail costs give 4 + 11 + 1 = 16. `access` also charges an access
word from an arbitrary legal state and transports by a paired symmetry.

The hypotheses require a B-word endpoint with exactly the selected
trit, or an explicit physical match to such an endpoint after access.
An arbitrary state with the twelve named colours need not have that
match. No count of additional native states or complete-slice bound is
claimed. The existing native audit of slice 6 is separate from the
kernel's physical representation.

## Recheck

Build `lean/` first. From the repository root run

```sh
LEAN_BIN=/path/to/lean-4.37.1/bin/lean python3 upper/construct23/check_selected_trit.py
```

The script serially builds the local imports and checks the final file.
Use `--list` to inspect the dependency order.
