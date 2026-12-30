# Run records

The integer labels are zero-based, ordered by increasing relaxed target index
from the pinned solver. The target order is in `targets.txt`. The CPU code
and the GPU used the same transition tables. Agreement tests the BFS and
path arithmetic independently, with a shared coordinate convention.

The hashes are SHA-256. Compressed tables and per-machine caches are excluded.
Checksums identify exact runs. They cannot certify that an enumeration is
complete. Solution words can differ across solver builds. The 2,928 original
representatives and their words are included directly as Lean inputs.
