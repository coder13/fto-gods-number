"""Generate a packed Lean proof of the 23-turn bound for one fixed body.

The ledger is independently verified before generation. The Lean proof
replays every lane and uses the checked corner-table closure.
"""
import argparse
import gzip
import hashlib
from pathlib import Path

from model import corner_tree, frames, play, require, solved
from run import parse
from target_ledger import catalogue_bases, verify_family


def packed(values):
    return '0x' + bytes(values)[::-1].hex()


def generate(family, data, out):
    verify_family(family, data)
    base_word = parse(catalogue_bases()[family])
    base = play(solved, base_word)
    generate_body(f'Body{family}', data, out, base, base_word, f'family {family}')


def generate_body(stem, data, out, base, base_word=None, description='body'):
    """Emit a conditional family theorem for an independently checked ledger.

    The base need only specify the body. A legal base path is optional.
    Callers must verify the ledger and bind it to the supplied base first.
    """
    lines = gzip.decompress(data).decode().splitlines()
    body = bytes.fromhex(lines[0].split()[1])
    require(base[24:] == body, 'base mismatch')
    corners = sorted(corner_tree())
    words = [parse(s) for s in lines[1:]]
    targets = [frames.index(play(c + body, w)) for c, w in zip(corners, words, strict=True)]
    require(len(words) == 11520 and max(map(len, words)) <= 23, 'word count or length')
    ns = f'Fto.Examples.{stem}'
    out.mkdir(parents=True, exist_ok=True)
    legal_base = (f"""theorem legal_base : legal base :=
  Fto.DiameterCertificate.legal_by_path base [{','.join(map(str, base_word))}] (by decide +kernel)
""" if base_word is not None else '')
    (out / f'{stem}Base.lean').write_text(f"""import Fto.FamilyCertificate

-- Generated from {description}, SHA-256 {hashlib.sha256(data).hexdigest()}.
namespace {ns}
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def base : State := readSite 0x{int.from_bytes(base, 'little'):x}
theorem bound : ∀ p, base p < 60 := by decide +kernel
{legal_base}
end {ns}
""")
    imports = []
    for part in range(5):
        module = f'{stem}Part{part}'
        imports.append(f'import Fto.Examples.{module}')
        with (out / f'{module}.lean').open('w') as f:
            print(f"""import Fto.Examples.{stem}Base
namespace {ns}
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
""", file=f)
            for k in range(part*9, (part+1)*9):
                lo, hi = k*256, (k+1)*256
                rows = [bytes(w).ljust(23, b'\xff') for w in words[lo:hi]]
                print(f'def b{k} : Batch := ⟨256, starts base {lo},', file=f)
                print(f'  {packed(targets[lo:hi])}, [', file=f)
                print(',\n'.join('  ' + packed(col) for col in zip(*rows)) + ']⟩', file=f)
                print(f'theorem g{k} : good b{k} = true := by decide +kernel', file=f)
                print(f'theorem l{k} : (b{k}).words.length ≤ 23 := by decide\n', file=f)
            print(f'end {ns}', file=f)
    with (out / f'{stem}.lean').open('w') as f:
        print('\n'.join(imports), file=f)
        print(f'namespace {ns}\nopen Fto.FamilyCertificate\n', file=f)
        print('theorem all_corners (i : Fin 11520) :\n'
              '    within (Fto.Fibre.join base (Fto.Fibre.corner i)) 23 := by', file=f)
        for k in range(44):
            print(f'  by_cases h{k} : i.val / 256 = {k}', file=f)
            print(f'  · exact chunk_index base (fun p => Nat.lt_trans (bound p) '
                  f'(by decide : 60 < 256)) {k} b{k} rfl rfl g{k} l{k} i h{k}', file=f)
        print('  have hi : i.val / 256 = 44 := by have := i.isLt; omega', file=f)
        print('  exact chunk_index base (fun p => Nat.lt_trans (bound p) '
              '(by decide : 60 < 256)) 44 b44 rfl rfl g44 l44 i hi', file=f)
        print("""\ntheorem covered {s : State} (hs : legal s) (hb : Fto.Fibre.sameBase s base) :
    within s 23 := family base bound all_corners hs hb

#print axioms covered
end """ + ns, file=f)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('family', type=int)
    p.add_argument('ledger', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    generate(a.family, a.ledger.read_bytes(), a.output)


if __name__ == '__main__':
    main()
