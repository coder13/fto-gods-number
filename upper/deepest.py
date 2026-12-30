"""Translate the two worked examples from Chaudhary's FTO computation §6.
Use the colour order and picture definition of Omelettehedron pattern.rs.
https://gist.github.com/ArhanChaudhary/726b0670d9fcb5a1eafb2578d8dd42b0
"""
from convert import record
from sym import generators
from convert import initial
from pathlib import Path

examples = [
    ("OWWWAGGGW BRRRYPPPR AGGGOWWWG YPPPBRRRP / RBBBPYYYB WOOOGAAAO PYYYRBBBY GAAAWOOOA",
     "B U F' BR' U' BR BL F' L BL' L R BR R' B' BL B U' BR F U BR"),
    ("WAOOAGGGW YRRRYPPPR AGGGOWWWG YPPPBRRRP / BYYBRYBBP AWOOGWWAO PYYYRBBBB GAAAOOOAW",
     "U' BR' BL BR U' F L' U' F' BL' B' BR BL' B' R BR' BL R' B' BR' B"),
]

def translate(picture, word):
    colors = 'WRPGBAOY'
    stickers = [None]*72
    for j, f in enumerate((0, 1, 3, 2, 4, 6, 7, 5)):
        l, r = (2, 1) if j%2==0 else (1, 2)
        if j >= 4:
            l, r = r, l
        for index, color in zip((l, 6+l, 3, 6+r, r, 3+r, 6, 3+l, 0),
                                picture.replace('/', ' ').split()[j]):
            stickers[9*f+index] = str(colors.index(color))
    return record(''.join(stickers)+'\t'+word)


def closure(start):
    s = start.to_bytes(60,'little')
    found, stack = {s}, [s]
    while stack:
        x=stack.pop()
        for p,c,_,_ in generators:
            y=bytes(c[x[i]] for i in p)
            if y not in found:
                found.add(y)
                stack.append(y)
    return {s for s in found if s[:4]==initial[:4]}

if __name__ == '__main__':
    lean = (Path(__file__).resolve().parents[1]/'lean/Fto/Deepest.lean').read_text()
    for (pic, word), count in zip(examples, (3, 48)):
        s, w, f = translate(pic, word)
        assert hex(s) in lean and str(w).replace(' ', '') in lean
        assert len(closure(s)) == count
        print('solved in', len(w), 'frame', f, 'canonical orbit', count)
