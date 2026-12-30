// Perform the entrance DFS just once per checkerboard and representative.
// The twelve rotations of its non-corners, each paired with 960 fixed
// corners, are equivalent to all spatial corners on the unrotated base.
use super::*;
use omelettehedron::{
    cube::defs,
    geometry::{mat_mul, rotation_group, transpose},
};
use std::{
    collections::BTreeSet,
    io::{BufRead, BufReader, BufWriter, Write},
};

type State = [u8; 72];
const FIX: usize = 960;
const ROT: usize = 12;
type Live = [[u64; 15]; ROT];

struct Frames {
    pos: Vec<Vec<usize>>,
    right: [Vec<usize>; ROT],
    exchange: [usize; ROT],
}
impl Frames {
    fn new(x: &Input) -> Self {
        let group = rotation_group();
        let pos: Vec<_> = group.iter().map(|r| defs().sm.whole(r)).collect();
        let sw = defs().sm.whole(&SWAP_AB);
        let col = FACES.map(|v| face_of_normal(mat_vec(&SWAP_AB, v)) as u8);
        let exchange = std::array::from_fn(|r| {
            let m = mat_mul(&mat_mul(&SWAP_AB, &group[r]), &transpose(&SWAP_AB));
            group.iter().position(|g| *g == m).unwrap()
        });
        let pc = &x.s.corners;
        let f = |r: usize, i: usize| pc.of_fixed[r * FIX + i] as usize;
        let spatial = |r, i| {
            let (cp, co) = pc.states[f(r, i)];
            Cube {
                cp,
                co,
                ..Cube::solved()
            }
            .to_stickers()
        };
        assert_eq!(
            pc.of_fixed.iter().copied().collect::<HashSet<_>>().len(),
            N_C
        );
        for (i, &(cp, co)) in corners().id_to_state.iter().enumerate() {
            let fixed = Cube {
                cp,
                co,
                ..Cube::solved()
            }
            .to_stickers();
            for r in 0..ROT {
                let u = spatial(r, i);
                let v = spatial(exchange[r], x.swap[i]);
                for &j in defs().corner_slots.iter().flatten() {
                    assert_eq!(fixed[pos[r][j]], u[j]);
                    assert_eq!(v[sw[j]], col[u[j] as usize]);
                }
            }
        }
        let transport = x.fast.as_ref().unwrap();
        let right =
            std::array::from_fn(|r| (0..N_C).map(|a| transport.product(f(r, 0), a)).collect());
        Self {
            pos,
            right,
            exchange,
        }
    }
    fn restore(&self, base: &State, r: usize, i: usize) -> State {
        let (cp, co) = corners().id_to_state[i];
        let mut s = Cube {
            cp,
            co,
            ..Cube::solved()
        }
        .to_stickers();
        let original = s;
        for j in 0..72 {
            s[self.pos[r][j]] = base[j];
        }
        for &j in defs().corner_slots.iter().flatten() {
            s[j] = original[j];
        }
        assert_eq!(Cube::from_stickers(&s).unwrap().to_stickers(), s);
        s
    }
}

fn count(live: &[u64; 15]) -> u64 {
    live.iter().map(|b| b.count_ones() as u64).sum()
}
pub(super) fn run(x: &Input, path: &str, output: Option<String>) {
    let frames = Frames::new(x);
    let fast = x.fast.as_ref().unwrap();
    let partial = x.partial.as_ref().unwrap();
    let mut survivors = BTreeSet::new();
    let mut previous = None;
    let mut rows = 0u64;
    let mut words = 0u64;
    let mut candidates = 0u64;
    let mut missed = 0u64;
    let start = Instant::now();
    let mut endpoints: [Vec<partial::Endpoint>; ROT] = std::array::from_fn(|_| vec![]);
    let mut seen = HashSet::new();
    let mut pathbuf = Vec::with_capacity(10);
    for line in BufReader::new(fs::File::open(path).unwrap()).lines() {
        let raw: State = line.unwrap().as_bytes().try_into().unwrap();
        assert!(raw.iter().all(|c| (b'0'..=b'7').contains(c)));
        let raw = raw.map(|b| b - b'0');
        assert!(previous.is_none_or(|p| p < raw));
        previous = Some(raw);
        let c = Cube::from_stickers(&raw).unwrap();
        assert_eq!(c.to_stickers(), raw);
        assert_eq!((c.cp, c.co), (Cube::solved().cp, Cube::solved().co));
        let mut live: Live = [[u64::MAX; 15]; ROT];
        for v in &mut endpoints {
            v.clear();
        }
        let prior = words;
        for b in [false, true] {
            if live == [[0; 15]; ROT] {
                break;
            }
            let y = if b { c.conjugate(&SWAP_AB).unwrap() } else { c };
            let i = x.ix.index(&Coords::of(&y));
            // As in --lazy, input must come from the depth >= 10 join.
            if x.d.get(i) == 2 {
                assert!([4121835715, 4124943795, 4127405819].contains(&i));
                continue;
            }
            assert_eq!(x.d.get(i), 1);
            seen.clear();
            visit(&x.ix, &x.d, y, 10, &mut pathbuf, &mut |z, w| {
                assert_eq!(w.len(), 10);
                assert_eq!(z, y.apply_seq(w));
                if !seen.insert(z) {
                    return true;
                }
                words += 1;
                let cfg = x.s.id(&z).unwrap();
                let q = x.s.pat.of_cfg[cfg as usize] as usize;
                let frame = x.s.rot[cfg as usize] as usize;
                let mut padded = [0; 16];
                padded[..12].copy_from_slice(&z.xb);
                let xb: Perm = x.s.pattern_xb(cfg, &padded)[..12].try_into().unwrap();
                let rank = x.t.rank[pack(xb)] as usize;
                let p = x.s.corners.of_fixed[frame * FIX + corners().id(&z) as usize] as usize;
                // On the exchanged side, conjugate both the initial
                // rotation and the fixed corners before acting by p.
                for r in 0..ROT {
                    if live[r] == [0; 15] {
                        continue;
                    }
                    let pc0 = frames.right[if b { frames.exchange[r] } else { r }][p];
                    endpoints[r].push(partial::Endpoint {
                        q,
                        xb,
                        pc0,
                        swapped: b,
                    });
                    fast.intersect(q, rank, pc0, b.then_some(&x.swap[..]), &mut live[r]);
                }
                live != [[0; 15]; ROT]
            });
            assert!(!seen.is_empty());
        }
        assert!(words > prior);
        for r in 0..ROT {
            if live[r] == [0; 15] {
                continue;
            }
            candidates += count(&live[r]);
            partial.check(x, &endpoints[r], &mut live[r]);
            missed += count(&live[r]);
            for (block, &bits) in live[r].iter().enumerate() {
                let mut mask = bits;
                while mask != 0 {
                    let a = 64 * block + mask.trailing_zeros() as usize;
                    assert!(survivors.insert(frames.restore(&raw, r, a)));
                    mask &= mask - 1;
                }
            }
        }
        rows += 1;
        if rows % 32768 == 0 {
            eprintln!(
                "reps {rows} elapsed {:.1}s survivors {missed}",
                start.elapsed().as_secs_f64()
            );
        }
    }
    assert_eq!(survivors.len() as u64, missed);
    let eligible = rows * N_C as u64;
    println!("representatives {rows} spatial tests {eligible} visited_side_endpoints {words}");
    println!(
        "partial candidates {candidates} additional covered {}",
        candidates - missed
    );
    println!("union left {missed}");
    if let Some(dest) = output {
        let mut f = BufWriter::new(fs::File::create(dest).unwrap());
        for s in survivors {
            f.write_all(&s.map(|i| i + b'0')).unwrap();
            f.write_all(b"\n").unwrap();
        }
        f.flush().unwrap();
    }
}
