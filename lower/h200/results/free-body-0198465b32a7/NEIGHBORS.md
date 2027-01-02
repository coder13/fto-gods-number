# One-turn transfer control

Run `python3 -B lower/h200/global_checker_free_body_neighbors.py`.
The script transports each source solution after one turn, commuting and
combining moves where valid, and retains all canonical-body transport ties.
It replays every retained offer in the native model and would dual-replay any
complete target body. The 16 resulting body orbits have 4,073–5,835 covered
corners each. None closes, and none matches the five named completed-body
files. None matches the frozen global-return gap bodies either.

This is a positive-only transport experiment. Uncovered corners have unknown
distance. It does not establish new complete-family or global coverage.
