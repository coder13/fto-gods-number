"""Copy a target-search pod using its local JSON family manifest."""
import json
from pathlib import Path
import sys

import runpod_batch_pull

if __name__=='__main__':
    manifest=Path(sys.argv.pop(1))
    families=json.loads(manifest.read_text())
    if not families or len(set(families))!=len(families) or min(families)<31:
        raise ValueError('invalid manifest')
    runpod_batch_pull.FAMILIES=tuple(families)
    raise SystemExit(runpod_batch_pull.main())
