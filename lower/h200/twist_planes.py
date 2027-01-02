"""Generate a packed twist lower bound. Run from any directory with Python 3.10+.

The training corpus and heuristic are untrusted. Lean checks all paths,
including skips and all final frames, independently of this producer.
"""
import argparse
from math import sqrt
from model import ROOT, moves, frames, require
from twist_blocks import TWIST
from operator import itemgetter

LEAN = ROOT/'lean/Fto/Lower'
MOVES = [itemgetter(*m) for m in moves]
PAIRS = (1,3,7,9,11,15)


def ball(starts, depth):
    seen = set(starts)
    front = seen
    for _ in range(depth):
        front = {bytes(move(x)) for move in MOVES for x in front} - seen
        seen = seen | front
    return seen


def feature_masks(rows):
    # Transpose eight truth values per output byte using byte translations.
    table = [bytes((v >> b) & 1 for v in range(256)) for b in range(6)]
    block = b''.join(rows)
    full = (1 << len(rows))-1
    for p in range(60):
        col = block[p::60]
        for b in range(6):
            bits = col.translate(table[b])
            mask = sum(int.from_bytes(bits[i::8],'little') << i for i in range(8))
            if 0 < mask < full:
                yield b,p,mask


def selected(rows,bits):
    for j,byte in enumerate(bits.to_bytes((len(rows)+7)//8,'little')):
        while byte:
            bit = byte & -byte
            yield rows[j*8 + bit.bit_length()-1]
            byte ^= bit


def train(left, right, nodes):
    """Split on the most discriminating single bit. Share identical subtrees."""
    rows = list(left) + list(right)
    features = list(feature_masks(rows))
    full = (1 << len(rows))-1
    first = (1 << len(left))-1


    def split(x,y):
        if not x:
            return '.yes'
        if not y:
            return '.no'
        a,b = x.bit_count(),y.bit_count()
        if len(rows) > 10000 and (a+b)*16 < len(rows):
            return train(list(selected(rows,x)),list(selected(rows,y)),nodes)
        # Minimize the sum of geometric means of the two class counts
        # left in each branch. A pure branch needs no more tests. The
        # floating-point score only chooses an untrusted classifier.
        best = float("inf")
        chosen = None
        for bit,site,mask in features:
            i,j = (x&mask).bit_count(),(y&mask).bit_count()
            if i+j in (0, a+b):
                continue
            cost = sqrt(i*j) + sqrt((a-i)*(b-j))
            if cost < best:
                chosen = bit,site,mask
                best = cost
                if cost == 0:
                    break
        if chosen is None:
            raise ValueError('intersection in training rows')
        bit,site,mask = chosen
        yes = split(x&mask,y&mask)
        no = split(x^(x&mask),y^(y&mask))
        return nodes.setdefault((bit,site,yes,no), 't'+str(len(nodes)))
    root = split(first,full^first)
    return root


def output_checks(f,a,b):
    for name, flag, depth, entries, domain in (
        ('safe','true',b,[f'Orbit.frame {r}' for r in range(12)], 'roots'),
        ('miss','false',a,[f'step (step target 0) {m}' for m in PAIRS], 'starts'),
    ):
        width = 1 if depth >= 4 else len(entries)
        proof = ''
        for i in range(0,len(entries),width):
            xs = ', '.join(entries[i:i+width])
            print(f'private theorem {name}{i} : Check classifier {depth} {flag} [{xs}] :=',file=f)
            print('  check_batch (by decide +kernel)',file=f)
            proof = f'(combine {proof} {name}{i})' if proof else f'{name}{i}'
        print(f'theorem {name} : Check classifier {depth} {flag} {domain} :=\n  {proof}',file=f)
    print(f'\ntheorem lower : ¬ within target {a+b+2} := exclude_batches safe miss',file=f)


def declarations(f, nodes, root):
    """Share common predicates and reused subtrees. Keep blocks shallow."""
    from collections import Counter
    uses = Counter(child for _, _, yes, no in nodes for child in (yes, no))
    for bit, site in sorted({(b, p) for b, p, _, _ in nodes}):
        print(f'private noncomputable def q{site}_{bit} := Test.ask {bit} {site}', file=f)
    refs = {'.yes': ('.yes', 0), '.no': ('.no', 0)}
    for (bit, site, yes, no), name in nodes.items():
        a, na = refs[yes]
        b, nb = refs[no]
        expr = f'q{site}_{bit} {a} {b}'
        size = 1 + na + nb
        if size >= 8 or uses[name] > 1 or name == root:
            print(f'private noncomputable def {name} : Test := {expr}', file=f)
            refs[name] = (name, 0)
        else:
            refs[name] = ('(' + expr + ')', size)


def generate(a,b):
    # Guard against stale code-generation tables. Lean checks the native
    # source relation again independently before any classifier is used.
    sources = (LEAN/'TwistPlanes.lean').read_text().split('-- BEGIN SOURCES')[1].split('-- END SOURCES')[0]
    for i in range(60):
        require(f'  | {i} => {[m[i] for m in moves]+[i]}\n' in sources, 'source map mismatch')
    left = ball([bytes(MOVES[m](MOVES[0](TWIST))) for m in PAIRS], a)
    right = ball(frames,b)
    if not left.isdisjoint(right):
        raise ValueError('a twist solution exists at this depth')
    nodes = {}
    root = train(left,right,nodes)
    d = a+b+2
    print('forward',len(left),'reverse',len(right),'nodes',len(nodes))
    out = LEAN/f'TwistPacked{d}.lean'
    with out.open('w') as f:
        print(f"""import Fto.Lower.TwistPlanes

-- Generated by lower/h200/twist_planes.py {a} {b}
namespace Fto.Lower.Twist.Planes.Depth{d}
set_option maxHeartbeats 200000000
set_option maxRecDepth 10000
set_option Elab.async false
""",file=f)
        declarations(f, nodes, root)
        print(f'\nnoncomputable def classifier : Test := {root}\n',file=f)
        output_checks(f,a,b)
        print(f"""\n#print axioms lower
end Fto.Lower.Twist.Planes.Depth{d}""",file=f)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('a',type=int,choices=range(1,5))
    p.add_argument('b',type=int,choices=range(1,5))
    args=p.parse_args()
    generate(args.a,args.b)
