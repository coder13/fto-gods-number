// After building anchors, from upper/ (select one release rlib):
// rustc --edition=2021 -O -C lto=fat -C panic=abort -C codegen-units=1 -L dependency=target/release/deps --extern omelettehedron=$(ls target/release/deps/libomelettehedron-*.rlib | head -1) audit_anchor_steps.rs -o ../data/upper/audit-anchor-steps
// (cd ../data/upper && RAYON_NUM_THREADS=1 ./audit-anchor-steps)
//
// Check the factorized semantics of long.cu moveTo and record against physical
// face turns. Trust the solver's sticker geometry and coordinate numbering.
// No reliance on the anchor generator, GPU execution or particular witnesses.
use omelettehedron::{
    chen::space::space,
    coord::mset,
    cube::{defs, permute_stickers, Cube},
    geometry::{
        class_preserving_group, face_of_normal, is_a_face, mat_vec, A_FACES, B_FACES, FACES,
    },
};
use std::io::Read;
const Q: usize = 37260;
const C: usize = 11520;
const M: usize = 369600;
const PAT: usize = 3 + 24 * 16 + 27 * 82 + 12 * 81;
const COR: usize = PAT + 58 * Q;
const TREE: usize = COR + 16 * C;
const RANK: usize = TREE + 2 * C * 81;
const SYM: usize = RANK + (1 << 24);
fn pack(v: [u8; 12]) -> usize {
    v.iter().rev().fold(0, |a, &b| 4 * a + b as usize)
}
fn main() {
    let t = std::fs::read("anchors.bin").unwrap();
    assert_eq!(t.len(), 4 * (SYM + 24 * M));
    let at = |i: usize| u32::from_le_bytes(t[4 * i..4 * i + 4].try_into().unwrap()) as usize;
    let mut rel = vec![0; 4 + 2 * C * 24];
    std::fs::File::open("relative.bin")
        .unwrap()
        .read_exact(&mut rel)
        .unwrap();
    assert_eq!(&rel[..4], b"REL1");
    let s = space();
    let d = defs();
    let z = Cube::solved();
    assert_eq!(at(0), 0x414e4331);
    assert_eq!(at(2), pack(z.xb));
    assert_eq!(s.corners.states[0], (z.cp, z.co));
    let cfg = |q: usize| s.cfgs[s.pat.cfg[q] as usize];
    assert_eq!(cfg(0), (z.xa, z.ep));
    let turns = s
        .pat
        .pmove
        .map(|p| d.sm.face_turn((p / 2) as usize, p % 2 == 0));
    let bmask = at(1);
    // An accepted A child must still index TREE. Every jump resets
    // run before each nibble and ends on B, so needs no interior run.
    assert!(bmask < 65536);
    for r in 0..C * 81 {
        let mask = at(TREE + 2 * r + 1);
        assert!(mask < 65536);
        assert!(at(TREE + 2 * r) + (mask & !bmask).count_ones() as usize <= C * 81);
    }
    let mut allowed = 0;
    for m in 0..16 {
        assert_eq!(
            bmask >> m & 1 == 0,
            is_a_face((s.pat.pmove[m] / 2) as usize)
        );
        assert!(!turns[..m].contains(&turns[m]));
    }
    for q in 0..Q {
        let (xa, ep) = cfg(q);
        let st = Cube { xa, ep, ..z }.to_stickers();
        let p = PAT + 58 * q;
        for last in 0..17 {
            assert!(at(p + 25 + last) < 65536);
        }
        for m in 0..16 {
            let word = at(p + 42 + m);
            let dst = s.pat.next[q][m] as usize;
            if dst == 65535 {
                assert_eq!(word, 0xffffffff);
                for last in 0..17 {
                    assert_eq!(at(p + 25 + last) >> m & 1, 0);
                }
                continue;
            }
            assert_eq!(word & 65535, dst);
            assert_eq!(word >> 16, at(PAT + 58 * dst + 25 + m));
            let y = Cube::from_stickers(&permute_stickers(&st, &turns[m])).unwrap();
            assert_eq!((y.xa, y.ep), cfg(dst));
            allowed += 1;
        }
    }
    println!("{} ordinary pattern arcs checked", allowed);
    // Track the original B site at each physical destination along A words.
    // For each corner c this gives a decoding of normalized b into site colours.
    let bsite = |p: usize| d.b_pos.iter().position(|&x| x == p).unwrap();
    let mut decode = vec![[usize::MAX; 12]; C];
    decode[0] = std::array::from_fn(|i| i);
    let mut queue = vec![0];
    for j in 0..C {
        let c = queue[j];
        for m in 0..16 {
            if bmask >> m & 1 != 0 {
                continue;
            }
            let next = at(COR + 16 * c + m) & 65535;
            if decode[next][0] == usize::MAX {
                for i in 0..12 {
                    decode[next][bsite(turns[m][d.b_pos[i]])] = decode[c][i];
                }
                queue.push(next);
            }
        }
    }
    assert_eq!(queue.len(), C);
    for c in 0..C {
        let (cp, co) = s.corners.states[c];
        let st = Cube { cp, co, ..z }.to_stickers();
        for m in 0..16 {
            let y = Cube::from_stickers(&permute_stickers(&st, &turns[m])).unwrap();
            let w = at(COR + 16 * c + m);
            let next = w & 65535;
            assert_eq!((y.cp, y.co), s.corners.states[next]);
            // The three XORs in moveTo are linear on the 24 bits. Testing
            // every basis vector also checks malformed or overlapping shift fields.
            if bmask >> m & 1 == 0 {
                assert_eq!(w >> 16, 0);
            }
            let [a, b, l] = [(w >> 16) & 31, (w >> 21) & 31, w >> 26];
            assert!(a < 24 && b < 24 && l < 24);
            for i in 0..12 {
                let dest = bsite(turns[m][d.b_pos[i]]);
                for bit in 0..2 {
                    let x = 1u32 << (2 * decode[c][i] + bit);
                    let flip = |u: usize, v: usize| (((x >> u) ^ (x >> v)) & 3) << u;
                    assert_eq!(
                        x ^ flip(a, b) ^ flip(b, l) ^ flip(l, a),
                        1u32 << (2 * decode[next][dest] + bit)
                    );
                }
            }
        }
    }
    println!("{} corner moves checked on 24 basis vectors each", C * 16);
    let ms = mset();
    for b in 0..M {
        assert_eq!(at(RANK + pack(ms.unrank(b as u32))), b);
    }
    // Undo the encoded turn trits on each physical image. Every way
    // in a given component must land on one common configuration.
    let mut roots = [None; 27];
    let mut ways = 0;
    let group = class_preserving_group();
    assert_eq!(group.len(), 24);
    for (k, g) in group.iter().enumerate() {
        let sym = d.sm.whole(g);
        for m in 0..16 {
            let n = at(3 + 16 * k + m);
            for i in 0..72 {
                assert_eq!(sym[turns[m][i]], turns[n][sym[i]]);
            }
        }
        let dest: [usize; 12] = std::array::from_fn(|i| bsite(sym[d.b_pos[i]]));
        let colour = B_FACES.map(|f| {
            B_FACES
                .iter()
                .position(|&h| h == face_of_normal(mat_vec(g, FACES[f])))
                .unwrap() as u8
        });
        for c in 0..C {
            let (cp, co) = s.corners.states[c];
            let y = Cube { cp, co, ..z }.conjugate(g).unwrap();
            let j = 4 + 2 * (24 * c + k);
            let next = u16::from_le_bytes(rel[j..j + 2].try_into().unwrap()) as usize;
            assert_eq!((y.cp, y.co), s.corners.states[next]);
            for i in 0..12 {
                assert_eq!(decode[next][dest[i]], dest[decode[c][i]]);
            }
        }
        for b in 0..M {
            let v = ms.unrank(b as u32);
            let mut out = [0; 12];
            for i in 0..12 {
                out[dest[i]] = colour[v[i] as usize];
            }
            assert_eq!(at(SYM + k * M + b), ms.rank(&out) as usize);
        }
        for q in 0..Q {
            let p = PAT + 58 * q;
            let n = at(p) & 255;
            assert!((1..=24).contains(&n));
            for j in 1..=n {
                let code = at(p + j);
                assert!(code >> 8 < 24 && code & 255 < 81);
                if code >> 8 != k {
                    continue;
                }
                let (xa, ep) = cfg(q);
                let mut st = Cube { xa, ep, ..z }.conjugate(g).unwrap().to_stickers();
                let mut e = code & 255;
                for f in A_FACES {
                    let inv = d.sm.face_turn(f, false);
                    for _ in 0..e % 3 {
                        st = permute_stickers(&st, &inv);
                    }
                    e /= 3;
                }
                let y = Cube::from_stickers(&st).unwrap();
                let root = (y.xa, y.ep);
                let saved = &mut roots[at(p) >> 8];
                assert_eq!(*saved.get_or_insert(root), root);
                ways += 1;
            }
        }
    }
    for i in 0..27 {
        assert!(roots[i].is_some() && !roots[..i].contains(&roots[i]));
    }
    println!(
        "{} normalizers, {} corner images, {} B ranks checked",
        ways,
        C * 24,
        M * 24
    );
}
