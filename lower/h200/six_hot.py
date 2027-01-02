"""Single-thread synthetic benchmark on real shared-graph links, no BFS.

From the repo root run python3 -B lower/h200/six_hot.py on ARM64.
Mode 0 chains the original applyRow and does two table probes.
Mode 1 fuses the centers and uses the same pair of probes.
Mode 2 tests two 24-bit center hashes before computing the corner or
checking the exact table. Both targets share center coordinates.

All modes include per-path setup and exclude destination-table setup.
filter_ms separately measures the extra filter construction. The data
use real center multiplicities and a fixed PRNG seed, with synthetic hits.
This models a trivial-stabilizer bucket. Other buckets need normalization.
The probe timings exclude file I/O, shell generation and route recovery.
"""
from pathlib import Path
import subprocess
import os
from tempfile import TemporaryDirectory
from six_shared import model,write

here=Path(__file__).resolve().parent
with TemporaryDirectory(prefix='six_hot_') as tmp:
    root=Path(tmp)
    env=dict(os.environ,TMPDIR=tmp)
    exe=root/'hot'
    subprocess.run(['c++','-std=c++17','-O3','-march=native',here/'six_hot.cpp','-o',exe],
                   check=True,env=env)
    os.environ['TMPDIR']=tmp
    _,cs=model(root)
    write(root,cs)
    subprocess.run([exe],check=True,cwd=root)
