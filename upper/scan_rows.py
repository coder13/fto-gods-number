"""Generate bounded per-move Lean checks of a contiguous range of rows.

From lean/, after the 21 primitives, use lake env python3 -B
../upper/scan_rows.py --first 1 --until 2. Each rank row compiles once.
Output lives under data/upper/bitroute. Scratch masks are overwritten for
each new row. Use --retain if the individual proof objects are wanted.
"""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import os
import shutil
import subprocess as sp
import sys
import time

from isolated_rows import write, install
from row_witness import path

ROOT = Path('../data/upper/bitroute')
LIB = ROOT/'lib'
SRC = ROOT/'inputs'
NS = 'Fto.Physical.ProductGraph.BitDownhill'
OPEN = '''open RankPlanes Projection Primitives
set_option maxHeartbeats 500000000
set_option maxRecDepth 16384
set_option shiftLeft.threshold 10000000
'''


def compile_rank(i):
    name = f'Inputs/R{i}'
    src = SRC/(name+'.lean')
    dest = LIB/(name+'.olean')
    stamp = LIB/(name+'.digest')
    code = f'''import Fto.RouteInput
import Fto.RankPlanes
namespace {NS}.Input
def r{i} : RankPlanes.Plane :=
  ⟨'''+',\n   '.join(f'readRankColumn "{ROOT}/row{i}.bin" {j}' for j in range(4))+f'''⟩
end {NS}.Input
'''
    digest = sha256(code.encode()+(ROOT/f'row{i}.bin').read_bytes()).hexdigest()
    if dest.exists() and stamp.exists() and stamp.read_text() == digest:
        return
    write(src,code)
    temp = dest.with_suffix('.building')
    sp.run(['lean','--root='+str(SRC),'-o',temp,src],check=True)
    temp.replace(dest)
    stamp.write_text(digest)


def scan(i,rows,folder):
    yield ('import Fto.RowKernel\nimport Mini.Primitives' if NS == 'Fto.RowKernel' else
           'import Fto.RowScan\nimport Trials.Primitives')
    for j in rows:
        yield f'import Inputs.R{j}'
    yield f'namespace {NS}.Scan{i}\n{OPEN}'
    base = ''.join(f'if c.val = {j} then Input.r{j} else ' for j in rows[1:])
    yield f'def sample (c : C) : Plane := {base}Input.r{i}'
    for m in range(16):
        yield f'''def low{m} := readRankColumn "{folder}/less-{m}.bin" 0
theorem m{m} : part sample networks {i} [{m}] = low{m} := by decide +kernel'''
    names = ', '.join(f'low{m}' for m in range(16))
    choices = ' ∨ '.join(f'm = {m}' for m in range(16))
    cases = '|'.join(['rfl']*16)
    yield f'''def lower (m : Move) := [{names}].getD m.val 0
theorem single (m : Move) : part sample networks {i} [m] = lower m := by
  have h := (by decide +kernel : ∀ m : Move, {choices}) m
  rcases h with {cases}'''
    for m in range(16):
        yield f'  · exact m{m}'
    assumptions = ' '.join(f'(h{j} : p {j} = Input.r{j})' for j in rows)
    target = f'CentreGraph.dest (CentreGraph.code {i} m)'
    disj = ' ∨ '.join(f'{target} = {j}' for j in rows)
    alternatives = '|'.join(['h']*len(rows))
    yield f'''
theorem parts (ms : List Move) : part sample networks {i} ms = unionMask lower ms := by
  induction ms with
  | nil => rfl
  | cons m ms ih =>
    rw [show m :: ms = [m] ++ ms from rfl, part_append, single, ih]
    rfl

theorem localScan : scan sample networks {i} = true :=
  scan_of_part (parts _) (by decide +kernel)

theorem rowChecked (p : Table) {assumptions} :
    scan p networks {i} = true := by
  have agree (m : Move) : p ({target}) = sample ({target}) := by
    have h := (by decide +kernel : ∀ m : Move, {disj}) m
    rcases h with {alternatives}'''
    for j in rows:
        yield f'    · rw [h,h{j}]; rfl'
    yield f'''  exact (scan_eq networks (show p {i} = sample {i} from h{i}) agree).trans localScan
#print axioms rowChecked
end {NS}.Scan{i}
'''


def prepare(i,folder,reserve,native):
    if shutil.disk_usage(ROOT).free < reserve * 2**30:
        raise RuntimeError('disk space below reserve before row '+str(i))
    start = time.monotonic()
    rows = [i]+sorted({path(i,m)[0] for m in range(16)}-{i})
    with (folder/f'row{i}.log').open('w') as out:
        script = 'fast_prepare.py' if native else 'row_witness.py'
        sp.run([sys.executable,'-B','../../upper/'+script,str(i),
                '--scratch',str(folder.resolve())],cwd=ROOT.parent,stdout=out,check=True)
    for j in rows:
        compile_rank(j)
    return i,folder,rows,time.monotonic()-start


def verify(i,folder,rows,preparation,retain):
    ready = time.monotonic()
    name = f'Scans/S{i}'
    src = SRC/(name+'.lean')
    write(src,'\n'.join(scan(i,rows,folder)))
    log = folder/f'check{i}.log'
    dest = LIB/(name+'.olean')
    opts = ['-o',str(dest)] if retain else []
    with log.open('w') as out:
        sp.run(['lean','--root='+str(SRC),*opts,src],stdout=out,stderr=sp.STDOUT,check=True)
    text = log.read_text()
    assert 'depends on axioms' in text and 'sorryAx' not in text and 'error:' not in text
    digest = sha256()
    for j in rows:
        digest.update((ROOT/f'row{j}.bin').read_bytes())
    for m in range(16):
        digest.update((folder/f'less-{m}.bin').read_bytes())
    print(i,'ranks',len(rows),'inputs',digest.hexdigest(),'prepare',round(preparation,1),
          'kernel',round(time.monotonic()-ready,1),flush=True)


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--first',required=True,type=int)
    p.add_argument('--until',required=True,type=int)
    p.add_argument('--retain',action='store_true')
    p.add_argument('--native',action='store_true',
                   help='prepare swap masks using the compiled fast-prep/route.so')
    p.add_argument('--pipeline',action='store_true',
                   help='prepare the next row during the current kernel check')
    p.add_argument('--reserve-gib',type=int,default=9)
    p.add_argument('--isolated',action='store_true',help='load only the row kernel and checked network inputs')
    p.add_argument('--descending',action='store_true',help='visit the highest rows first (serial only)')
    p.add_argument('--min-mib',type=int,default=0,help='wait between rows on a low-memory Linux host')
    p.add_argument('--pause',type=Path,help='pause between rows while this file exists')
    a = p.parse_args()
    assert 0 <= a.first < a.until <= 1396 and a.reserve_gib >= 0
    assert __debug__ and a.min_mib >= 0
    assert not a.pipeline or not (a.descending or a.min_mib or a.pause)
    if a.isolated:
        LIB = ROOT/'isolated-lib'
        SRC = ROOT/'isolated-inputs'
        NS = 'Fto.RowKernel'
        OPEN = OPEN.replace('Projection ','')
    else:
        assert (LIB/'Trials/Primitives.olean').is_file()
    os.environ['LEAN_PATH'] = str(LIB.resolve()) + os.pathsep + os.environ['LEAN_PATH']
    os.environ['LEAN_NUM_THREADS'] = '1'
    folder = ROOT/f'worker-{a.first}'
    folder.mkdir(exist_ok=True)
    for d in (LIB,SRC):
        for name in ('Inputs','Scans'):
            (d/name).mkdir(exist_ok=True,parents=True)
    if a.isolated:
        install(ROOT,SRC,LIB)
    if not a.pipeline:
        def ready():
            if a.pause and a.pause.exists():
                return False
            if not a.min_mib:
                return True
            line, = (s for s in Path('/proc/meminfo').read_text().splitlines()
                     if s.startswith('MemAvailable:'))
            return int(line.split()[1])//1024 >= a.min_mib
        todo = range(a.first,a.until)
        for i in (reversed(todo) if a.descending else todo):
            while not ready():
                time.sleep(20)
            verify(*prepare(i,folder,a.reserve_gib,a.native),a.retain)
    else:
        other = ROOT/f'worker-{a.first}-alternate'
        other.mkdir(exist_ok=True)
        with ThreadPoolExecutor(max_workers=1) as worker:
            future = worker.submit(prepare,a.first,folder,a.reserve_gib,a.native)
            for i in range(a.first,a.until):
                row = future.result()
                if i+1 < a.until:
                    folder,other = other,folder
                    future = worker.submit(prepare,i+1,folder,a.reserve_gib,a.native)
                verify(*row,a.retain)
