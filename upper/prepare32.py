"""Generate all 766 short-family plans on the CPU. Publish each atomically."""
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from hashlib import sha256
from uniform_blocks import prepare, path, ROOT, DB

HERE = Path(__file__).resolve().parent
REFERENCE = {name: h for h, name in (line.split() for line in
             (HERE/'results/run32-reference.sha256').read_text().splitlines())}


def verify(f):
    h = sha256(f.read_bytes()).hexdigest()
    if f.name in REFERENCE and h != REFERENCE[f.name]:
        raise ValueError(f'{f}: got {h}, expected {REFERENCE[f.name]}')
    return h


def build(i):
    name = path(i, 'plans')
    assert name.name in REFERENCE
    if not name.exists():
        prepare(i)
    return verify(name)


if __name__ == '__main__':
    assert __debug__ and sha256(Path(DB).read_bytes()).hexdigest() == '3ab463f800cbb3ccd78c7a721fd9f707150e3995a8e396d782611121dd9168dd'
    ROOT.mkdir(exist_ok=True)
    t = time.monotonic()
    # Reserve cores for the active GPU pass, route generation and refinement.
    with ThreadPoolExecutor(max_workers=int(os.environ.get('PLANNERS', '15'))) as pool:
        for i,h in enumerate(pool.map(build,range(766))):
            print(i,h,round(time.monotonic()-t,2),flush=True)
    print('766 plan hashes matched')
