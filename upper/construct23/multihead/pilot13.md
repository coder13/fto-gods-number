# One physical 13-turn multihead control

The native prefix1053 archive has 13 heads for cut 12, key 1002330. The
first head is frame 7, `09bcfa976aebd`. The native program constructs the
labelled 11520 × 81 B-action distance table, checks that all 13 arrivals
are in the same full-state B orbit, and selects a charged repair for each
of the 32 exceptional radius-10 actions. Each repair records an explicit
B action, solved frame, and complete solution word. `Prefix1053Pilot13`
checks the action, price, and all 60 physical sites in Lean. Its
`full_orbit` theorem covers every B continuation of this one root.

This is a single control. The other 12 heads are search aids. Their
alignment and shortest distances are not premises of the Lean theorem.
The theorem does not establish disjointness from other archive roots or
global novelty. The fingerprint decoder for the native five-probe key
is still an unproved obligation in `CornerFingerprint`.

From the repository root, reproduce the native proposal with

```sh
tmp=$(mktemp -d)
mkdir "$tmp/run"
cp upper/construct23/multihead/model.txt "$tmp/model.txt"
cp upper/construct23/multihead/{pilot-heads.tsv,shell.tsv} "$tmp/run/"
c++ -O2 -std=c++17 upper/construct23/multihead/pilot13.cpp -o "$tmp/pilot"
(cd "$tmp/run" && ../pilot)
cmp "$tmp/run/pilot-repairs.tsv" upper/construct23/multihead/pilot-repairs.tsv
python3 upper/construct23/multihead/generate_pilot.py
```

Build `MultiheadAny.lean` before `Prefix1053Pilot13.lean` using the
Lean commands in the parent README. The latter passed a serial kernel
check in 10.4 seconds on this Mac, with `propext`, `Classical.choice`,
and `Quot.sound`. Native input hashes for the two pilot TSVs are
`0a9123b1b300f6db814b2cacd4cf39474fa9d892a5622e9a61c0c66706f524b9`
and `84601706738cb9b863ff11ac936a866abbbfc1fc0b69aebfd8a827fcb9616a3f`.
