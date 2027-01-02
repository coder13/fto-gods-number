# Native alignment sample

Six archived physical edge rows (IDs 0, 1, 2, 3, 1000, 100000) and all
16 signed turns were checked against the archived adjacency table. The
96 destination keys and native symmetry indices are in
`native-graph-sample.json`. The source census, adjacency file, and exported
native actions used for this check have SHA-256 hashes
`091deb46347a05e5b571e75d68990bca89c0f7fb9e29fe771f458850d05d6cfa`,
`703a3ae3b7cc4df7f46f0ade03dc3315ca442400eed02bf84f91708ac6535958`,
and `dc18e1a05808849badae22ffb99b4394af7088e6b7b3a192f0d5f42e7da34cc2`,
respectively. The census and adjacency are external archived inputs.

`NativeGraphSample.replay` checks the 96 move/symmetry pairs against the
native site and label actions. `NativeGraphBridge.aligned` connects those
replays to the vertex equality required by `Geometry.indexed_sound`.
The destination IDs are checked by the Python audit against the archived
census. These certificates do not cover the other graph rows or any offer
counts.

From `lean/`, export the native action table with
`lake env lean --run ../upper/construct23/export_native_edge_actions.lean`.
Run `python3 -B ../upper/construct23/audit_native_graph_sample.py ACTIONS CENSUS ARCS`
with the archived input paths. The output should match the JSON. Regenerate
`NativeGraphSample.lean` with
`python3 -B ../upper/construct23/generate_native_graph_sample.py ../upper/construct23/native-graph-sample.json`.

To check the bridge, compile `OrbitMaximum.lean` and `NativeGraphSample.lean`
with `lake env lean -j1 --root=../upper/construct23 -o DIR/NAME.olean FILE`,
using an existing temporary directory for `DIR` and the corresponding module
name for `NAME`. Set `LEAN_PATH=DIR` when running `lake env lean -j1
../upper/construct23/NativeGraphBridge.lean`.
