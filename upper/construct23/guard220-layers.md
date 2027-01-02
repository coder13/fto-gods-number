# Variable-cost guard lift

`Guard220Layers.upper_of_side_reach` is the physical costed implication
for the side-wise selective guard plan. Use the two original side guards
as g₀/g₁, the selected subsets as h₀/h₁, and the exceptional side
partitions as e₀/e₁. It requires:

- every original guarded state to have a ≤22-turn solution;
- every selected guarded state to have a ≤21-turn solution;
- every state satisfying both exceptional predicates to have a ≤23-turn solution;
- on each side, failure of ≤1 access to its original guard implies
  ≤2 access to its selected guard or membership in its exceptional set.

The implication charges each access word and uses the actual full state.
It does not assume the selected sets are symmetry-closed.

`selected_arithmetic` checks the arithmetic for the native guard220
counts, assuming 15,400 partitions per side, 3,073 original guard
partitions per side, 142/139 selected partitions, and 24 color
assignments per side. The original guard has 49,078,120,896 named
pairs, of which 2,481,213,312 are selected and 46,596,907,584 remain.
The exceptional named pairs number 576 under the native classification.
The arithmetic does not verify the partition enumeration, classification,
or any of the full-state solution budgets. The center-equality transfer
in `Guard219Lift` can reduce side-access checks to representatives.
No global bound follows until the premises are discharged.

## Physical partition transfer control

`GuardPatternTransfer.pattern_run` checks a physical site pullback and
an equality-class map. It transports a side partition through a move
word for any colors with that equality pattern. The concrete
`control_entry` uses [0,1] to enter selected side-0 partition 472
from a partition outside the native one-step guard. Its physical
pullback and equality map are kernel-checked. This is one entry
control, with no ≤21 solution supplied for its destination.

`guard220/check_control.py MODEL_JSON SELECTIVE_JSON` checks the
control's native selection and one-step exclusion. The source files
for this check have SHA-256 values

- guard219/model.json `1d19ee922f4e2a95ae758d72aecef4e19c6597dbf88db1f2533f5e59e673f2ca`
- guard220/selective.json `203f4440b19581ddbb886b1167896624dda82c954b8e7250ca3f296c652d9db7`

The model and selection files are in the coordinator's work/month
directory. The full 1,193 far partitions per side still require a
checked selection/access bridge.
