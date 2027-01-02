#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B - <<'PY'
import gzip,hashlib,pathlib
p=pathlib.Path("model.bin")
data=gzip.decompress(pathlib.Path("model.bin.gz").read_bytes())
assert hashlib.sha256(data).hexdigest()=="da01dd612cc0e2dbb69070189e80efb03f74d4e20e636639f291647a9976a895"
p.write_bytes(data)
PY
CXX=${CXX:-c++}
for name in batch_edge batch_exhaust target_exclude ledger_merge ledger_compare ledger_stats; do
  "$CXX" -O3 -std=c++17 -pthread "$name.cpp" -lz -o "$name"
done
"$CXX" -O3 -std=c++17 transfer-union/union.cpp -lz -o transfer-union/union

for name in census pilot; do
  "$CXX" -O3 -std=c++17 -pthread "bridge-alternatives/$name.cpp" -lz -o "bridge-alternatives/$name"
done

"$CXX" -O3 -std=c++17 -pthread -DCHEAP_THRESHOLDS batch_exhaust.cpp -lz -o return-transports/batch_cheap
for name in search edge_kernel union union_stream palette_transport edge_closure body_projection body_extend body_mitm body_witness kernel_three export_corner_ids pure_centers post_transport transport_collision center_transport center_sources transport_pin_cover center_repair center_word_bound fiber_neighbors center_two_move_cover audit_fiber_neighbors_two center_word_fiber_fast center_word_fiber_cumulative center_word_fiber_capacity_routes fiber_stabilizers fiber_key_normalize audit_uniform_packed; do
  "$CXX" -O3 -std=c++17 -pthread "return-transports/$name.cpp" -lz -o "return-transports/$name"
done
