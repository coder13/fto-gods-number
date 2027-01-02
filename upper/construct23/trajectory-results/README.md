# Bounded trajectory and window tests

The frozen target panel contains 272 full states remaining after the
four earlier rewrite receipts. These tests seek additional constructive
solutions. They make no distance-exclusion claim.

* Depth 2 joins all 225 normalized prefixes per target to intermediate
  states of the 282-body source ledger, under the checked symmetry
  actions. It found zero exact matches. Native search took 31.0 seconds,
  preparation 4.7 seconds.
* Depth 3 used 32 targets selected by a fixed state hash. It found zero
  matches, taking 38.6 seconds native and 4.5 seconds preparation.
* Substituting the sparse exact labelled-site shortening overlay into the
  source ledger also found zero matches at depth 2. Its input SHA-256 is
  recorded in the result. The overlay is reproducible and is not stored
  as a second copy of the large source bank.
* State-specific window searches on two preselected near words per target
  found zero solutions at maximum spans 7 and 8. The corrected join is
  checked by native replay and a planted end-to-end control. An earlier
  version used the inverse permutation in the wrong direction, so its
  negative result was invalid. The recorded results here are from the
  corrected implementation.

The source manifests, target residuals, solution files and controls are
included alongside the reports. These tests cover the given source words
and bounded joins only.

## Reproduction

From the repository root

```sh
c++ -O3 -std=c++17 upper/construct23/trajectory_join.cpp -o /tmp/fto-trajectory
c++ -O3 -std=c++17 upper/construct23/state_window.cpp -o /tmp/fto-window
python3 -B upper/construct23/trajectory_control.py --native /tmp/fto-trajectory --output /tmp/fto-trajectory-control.json
python3 -B upper/construct23/trajectory_join.py --native /tmp/fto-trajectory --depth 2 --output /tmp/fto-trajectory-2
python3 -B upper/construct23/trajectory_join.py --native /tmp/fto-trajectory --depth 3 --sample 32 --output /tmp/fto-trajectory-3
python3 -B upper/construct23/shorten_ledgers.py --long-rules upper/construct23/long-rewrites/rules.tsv --output /tmp/fto-overlay
python3 -B upper/construct23/trajectory_join.py --native /tmp/fto-trajectory --depth 2 --improved /tmp/fto-overlay/improved.tsv --output /tmp/fto-trajectory-overlay
python3 -B upper/construct23/state_window_control.py --native /tmp/fto-window --output /tmp/fto-window-control.json
python3 -B upper/construct23/state_window.py upper/construct23/symbolic-targets/long/near.tsv upper/construct23/symbolic-targets/targets.tsv --native /tmp/fto-window --span 8 --output /tmp/fto-window-8
```
