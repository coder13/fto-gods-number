# Body-local bridges and slack certificates

The frozen body6576 splice union contains 2,261 positive witnesses. A bounded
search joins prefixes and suffixes through at most two intervening turns,
retaining the full non-corner body and checking both puzzle models. It found
four additional targets. The bridge receipt records both source cuts and
the intervening scramble. The packed Lean bound is in Body6576Bridge.

The extension experiment exports 59,696 distinct canonical targets from the
original 2,261 sources using one or two turns. Each target's solving scramble
is the inverse extension followed by the source's solving scramble. The
source-length-aware Lean batches prove all 2,261 source bounds.
TargetSlackSym.ballSym proves the general transport result, including the
boundedness required for symmetry. The target manifest maps each exported
key to its source batch, lane, length and extension. This mapping is checked
by Python, not by a separate kernel proof of each literal target.

The extension keys have zero overlap with the canonical keys of the splice
union, the four bridges, and region64. Other historical and live inventories
are outside this comparison. No entire additional body or global bound is
claimed.

Reproduce the native verification with

    python3 -B lower/h200/family_wave_scramble_extend_verify.py \
      lower/h200/results/family-wave/body-pilot-audit-v1 \
      lower/h200/results/family-wave/body-splice-width6-closure-v1 \
      lower/h200/results/family-wave/scramble-extend-v1

Generate the Lean source and manifests into a fresh directory with

    python3 -B lower/h200/global_checker_extension_lean.py /tmp/fto-extension-slack

Compare Body6576Slack.lean with lean/Fto/Lower/Body6576Slack.lean. Compile
TargetSlackSym first, then Body6576Slack using the project's Lean toolchain.
The bridge audit and its exact inputs are recorded in
body6576-bridge/report.json and the generator CLI.
