"""Generate the 3–6 anchor certificates from data/upper.

  python3 ../../upper/multi_anchor.py --sample 24 --width 12
  python3 ../../upper/multi_anchor.py --stats
  python3 ../../upper/multi_anchor.py

The first command writes MultiTrial.lean locally. The last writes modules under
lean/Fto/MultiAnchor and lean/Fto/MultiAnchorList.lean. A page is one source
for DuoCensus.Link. Its destination pages are H{ring:02}_{start..stop-1}.
"""
from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from mmap import mmap, ACCESS_READ
from pathlib import Path
from struct import Struct

from key_pages import SRC, WIDTH, A, pad, unpack
from sliced import packed

ROW = Struct('<B12sQQBI')
EXPECTED = {2: 41217, 3: 492054, 4: 20538, 5: 457, 6: 21}
NS = 'Fto.Physical.KeyBatch.MultiAnchor'


@dataclass
class Group:
    depth: int
    ring: int
    start: int
    stop: int
    keys: list

    @property
    def name(self):
        return f'M{self.depth}_{self.ring:02}_{self.start}'


def groups(data):
    # Index just the rows with a closing record, retaining offsets rather
    # than millions of Python objects for their decoded witnesses.
    records = [{} for _ in range(12)]
    for k, b, _, _, _, m in ROW.iter_unpack(data):
        if m == 2489:
            assert b not in records[k]
            records[k][b] = None
        elif m == 0:
            assert records[k][b] is None
            records[k][b] = []
    assert not records[0] and sum(map(len, records)) == 1176863
    for i, (k, b, _, _, _, _) in enumerate(ROW.iter_unpack(data)):
        offsets = records[k][b]
        if offsets is not None:
            offsets.append(i * ROW.size)
    counts = Counter(len(v) for r in records for v in r.values() if v is not None)
    assert counts == EXPECTED, counts
    for k in range(1, 12):
        items = sorted(records[k].items())
        for d in range(3, 7):
            # Avoid splitting a primary page between two sources. A link
            # then only needs a skip within one source, as in duo_census.
            size = 2 * WIDTH if d == 3 else len(items)
            for i in range(0, len(items), size):
                chosen = [(b, v) for b, v in items[i:i+size] if v is not None and len(v) == d]
                if chosen:
                    stop = (min(i+size, len(items)) + WIDTH-1) // WIDTH
                    yield Group(d, k, i//WIDTH, stop, chosen)


def decode(data, offsets):
    result = []
    for pos in offsets:
        _, _, a, w, f, m = ROW.unpack_from(data, pos)
        moves = unpack(w)
        assert len(moves) == 13 and f < 12
        assert (m == 2489) == (not result)
        assert (m == 0) == (pos == offsets[-1])
        cols = bytes(A.index(x)+16*y for x,y in zip(pad(unpack(a),13),moves))
        assert len(cols) == 13
        result.append((f,cols))
    return result


def page(data, g, width):
    name = g.name
    n = len(g.keys)
    checks = []

    def tree(start, count):
        if count <= width:
            key = f'{name}R{start}'
            checks.append(f'theorem {key} : FastAnchor.routes {name} {start} {count} := by decide +kernel')
            return key
        m = count//2
        return (f'(FastAnchor.join (t := {name}) {start} {m} {count-m}\n'
                f'    {tree(start,m)} {tree(start+m,count-m)})')

    proof = tree(0,n)
    keys, offsets = zip(*g.keys)
    columns = zip(*(decode(data, v) for v in offsets))

    def pair(rows):
        frames, words = zip(*rows)
        return packed(frames)+', [\n'+',\n'.join(map(packed,zip(*words)))+']'

    main, second, *extra = map(pair, columns)
    colours = ',\n'.join(map(packed, zip(*keys)))
    others = ',\n'.join('⟨'+x+'⟩' for x in extra)
    routes = '\n'.join(checks)
    return f'''namespace {NS}
set_option maxHeartbeats 150000000
set_option maxRecDepth 8192
def {name} : Pack := ⟨⟨{g.ring},{n},#[{colours}],{main}⟩,⟨{second}⟩,[{others}]⟩
theorem {name}A : {name}.main.goodAt 13 = true := by decide +kernel
theorem {name}B : {name}.anchors = true := by decide +kernel
{routes}
theorem {name}OK : {name}.ok = true :=
  FastAnchor.verifiedRoutes {name}A {name}B {proof}
end {NS}
'''


def catalogue(depth, pages):
    ns = NS + f'.Depth{depth}'
    names = [g.name for g in pages]
    total = sum(len(g.keys) for g in pages)
    return f'''
namespace {ns}
open Algebra Coverage
set_option maxHeartbeats 60000000
set_option maxRecDepth 8192

def packs : List Pack := [{', '.join(names)}]
theorem checked : packs.all Pack.ok = true := by
  simp only [packs,List.all_cons,List.all_nil,Bool.and_self,
    {', '.join(n+'OK' for n in names)}]

def pages := packs.map Pack.main
def entries := pages.flatMap Page.entries

theorem length : entries.length = {total} := by
  have len (p : Page) : p.entries.length = p.count := by simp [Page.entries]
  rw [entries,List.length_flatMap]
  simp only [len]
  decide +kernel

theorem unique : entries.Nodup := by
  apply distinct
  · decide +kernel
  · decide +kernel

theorem covered (db : NineTest.Complete NineRoutes.db) {{x : Entry}}
    (h : x ∈ entries) (w : Block) :
    within (run (keyState x.1 x.2) (turns w)) 22 :=
  allShifts db checked h w
end {ns}
'''


def combined(pages):
    depths = sorted({g.depth for g in pages})
    total = sum(len(g.keys) for g in pages)
    entries = ' ++ '.join(f'Depth{d}.entries' for d in depths)
    lengths = ', '.join(f'Depth{d}.length' for d in depths)
    cases = ''
    for d in reversed(depths[1:]):
        cases += f'  rcases List.mem_append.mp h with h | h\n  case inr => exact Depth{d}.covered db h w\n'
    return f'''
namespace {NS}
open Algebra Coverage

def entries := {entries}

theorem length : entries.length = {total} := by
  simp only [entries,List.length_append,{lengths}]
  <;> decide

theorem covered (db : NineTest.Complete NineRoutes.db) {{x : Entry}}
    (h : x ∈ entries) (w : Block) :
    within (run (keyState x.1 x.2) (turns w)) 22 := by
  unfold entries at h
{cases}  exact Depth{depths[0]}.covered db h w

end {NS}
'''


def write(path, code):
    if not path.exists() or path.read_text() != code:
        tmp = path.with_suffix('.tmp')
        tmp.write_text(code)
        tmp.replace(path)


def run(data, args):
    pages = sorted(groups(data), key=lambda g: (g.depth, g.ring, g.start))
    for d in range(3,7):
        sizes = [len(g.keys) for g in pages if g.depth == d]
        assert sum(sizes) == EXPECTED[d]
        print(f'{d} anchors, {len(sizes)} pages, {sum(sizes)} keys, largest {max(sizes)}')
    if args.stats:
        return
    header = 'import Fto.FastAnchor\n-- Generated by upper/multi_anchor.py\n'
    if args.sample:
        trial = []
        code = header
        for d in range(args.depth, args.depth + 1 + args.pair):
            g = next(g for g in pages if g.depth == d)
            g.keys = g.keys[:args.sample]
            trial.append(g)
            code += page(data,g,args.width) + catalogue(g.depth,[g])
        write(Path('MultiTrial.lean'), code + combined(trial))
        return
    folder = SRC / 'MultiAnchor'
    folder.mkdir(exist_ok=True)
    for g in pages:
        write(folder / (g.name+'.lean'), header + page(data,g,args.width))
    imports = ''.join(f'import Fto.MultiAnchor.{g.name}\n' for g in pages)
    code = ''.join(catalogue(d,[g for g in pages if g.depth == d]) for d in range(3,7))
    write(SRC/'MultiAnchorList.lean', imports + '-- Generated by upper/multi_anchor.py\n' + code + combined(pages))


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--sample',type=int)
    parser.add_argument('--depth',type=int,choices=range(3,7),default=3,help='trial anchor count')
    parser.add_argument('--width',type=int,default=128,help='maximum lanes per route reduction')
    parser.add_argument('--stats',action='store_true')
    parser.add_argument('--pair',action='store_true',help='include a second trial depth')
    args = parser.parse_args()
    if args.pair and (not args.sample or args.depth == 6):
        parser.error('--pair requires --sample and depth below 6')
    if args.width < 1 or (args.sample is not None and args.sample < 1):
        parser.error('width and sample must be positive')
    with Path('seven/new13-1-11.bin').open('rb') as f, mmap(f.fileno(),0,access=ACCESS_READ) as data:
        run(data, args)
