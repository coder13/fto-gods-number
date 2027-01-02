//! Count T positions with a 22-turn solution of the form (A-only suffix after
//! a radius-0 prefix of at most 12 or 13 moves), by covering free right H_A orbits.
//! See the orientation convention at the start of chen::space. A prefix is
//! played from solved and the resulting path can be reversed to solve.
//!
//! From upper/:
//!   cargo run --locked --release --bin anchors -- 12
//!   cargo run --locked --release --bin anchors -- 13
//!   cargo run --locked --release --bin anchors -- 13 --baseline
//! The last two runs should agree on all totals by label and orbit counts.
//! Raw leaf counts and internal representations of partial cells can differ.
//! The default depth-12 run preserves the original unpruned A-block log.
//! Use 12 --tree for the same coverage with A-block pruning.
//! The optional --near and --away variants also allow one excursion
//! of at most five moves from the target before the final A suffix.
//! Use --repeat for any number of such excursions within the prefix budget.
//!
//! These are counts of covered positions. Uncovered positions may have
//! other short solutions, including paths outside the radius-zero domain.
// Keep the legacy reports byte-compatible. --finish uses stdout
// exclusively for its machine-readable per-slot counts.
macro_rules! progress {
    ($($arg:tt)*) => {
        if matches!(std::env::args().nth(1).as_deref(), Some("--finish" | "--point-replay" | "--probe31" | "--repair-replay" | "--rare-replay")) {
            eprintln!($($arg)*)
        } else {
            println!($($arg)*)
        }
    };
}
use omelettehedron::{
    chen::space::{space, Space},
    coord::{mset, Coords, N_MSET},
    cube::Cube,
    geometry::{class_preserving_group, det, face_of_normal, is_a_face, mat_vec, A_FACES, FACES},
    tables::{AeIndex, AeSym},
};
use std::{collections::HashMap, time::Instant};
const N_C: usize = 11520;
const N_E: usize = 81;
const N_H: usize = N_C * N_E;
const N_Q: usize = 460 * N_E;
const NO: u16 = u16::MAX;
const SELECT: u32 = 26138916;
const EXTEND: u32 = 76929280;
type Perm = [u8; 12];
type GenMap = [usize; 16];

fn perm(a: Perm, b: Perm) -> Perm {
    std::array::from_fn(|i| a[b[i] as usize])
}
fn inverse(a: Perm) -> Perm {
    let mut u = [255; 12];
    for (i, &j) in a.iter().enumerate() {
        u[j as usize] = i as u8;
    }
    assert!(u.iter().all(|&j| j < 12));
    u
}
fn pack(a: Perm) -> usize {
    a.iter().rev().fold(0, |n, &v| 4 * n + v as usize)
}
fn trit(a: usize, i: usize) -> usize {
    a / [1, 3, 9, 27][i] % 3
}
fn plus(a: usize, b: usize) -> usize {
    (0..4)
        .rev()
        .fold(0, |n, i| 3 * n + (trit(a, i) + trit(b, i)) % 3)
}
fn minus(a: usize, b: usize) -> usize {
    (0..4)
        .rev()
        .fold(0, |n, i| 3 * n + (3 + trit(a, i) - trit(b, i)) % 3)
}
fn a_turns(s: &Space) -> [usize; 4] {
    A_FACES.map(|f| {
        s.pat
            .pmove
            .iter()
            .position(|&m| m as usize == 2 * f)
            .unwrap()
    })
}
fn walk_a(s: &Space, q: usize, e: usize) -> usize {
    a_turns(s).into_iter().enumerate().fold(q, |x, (i, m)| {
        (0..trit(e, i)).fold(x, |p, _| s.pat.next[p][m] as usize)
    })
}
// B-centre labels, indexed by their adjacent B *corner sticker* instead
// of by position, are invariant under an A turn. Under a B turn the
// normalized labels undergo a single 3-cycle, depending on the corners.
#[derive(Default, Clone, Copy)]
struct Cycle(u8, u8, u8);
impl Cycle {
    #[inline(always)]
    fn apply(self, x: u32) -> u32 {
        let Self(i, j, k) = self;
        let (a, b, c) = (x >> i, x >> j, x >> k);
        x ^ (((a ^ b) & 3) << i) ^ (((b ^ c) & 3) << j) ^ (((c ^ a) & 3) << k)
    }
}
struct Group {
    // shifts[anchor corner] lists other corner indices which can overlap
    // the set of 32 misses, and the corresponding index into overlap.
    dist: Vec<u8>,
    shifts: Vec<Vec<(u16, usize)>>,
    overlap: Vec<[u32; N_E]>,
    diff: Vec<[u8; N_E]>,
    bad: Vec<usize>,
    cycles: Vec<[Cycle; 16]>,
}
impl Group {
    fn new(s: &Space) -> Self {
        let mut moves = vec![];
        for (i, a) in a_turns(s).into_iter().enumerate() {
            for t in 0..2 {
                moves.push((a ^ t, [1, 3, 9, 27][i] * (1 + t)));
            }
        }
        // The A generators act on B-centre positions in precisely the
        // same way as on the 12 associated B corner stickers. Recover
        // that permutation for each corner assignment by A walks.
        assert_eq!(s.corners.solved, 0);
        let id: Perm = std::array::from_fn(|i| i as u8);
        let mut bp = vec![[255; 12]; N_C];
        bp[0] = id;
        let mut q = vec![0];
        let mut i = 0;
        while i < q.len() {
            let c = q[i];
            i += 1;
            for &(m, _) in &moves {
                let n = s.corners.next[c][m] as usize;
                let b = perm(bp[c], s.pat.xb_src[m]);
                if bp[n][0] == 255 {
                    bp[n] = b;
                    q.push(n);
                }
                assert_eq!(bp[n], b);
            }
        }
        let index: HashMap<Perm, usize> = bp
            .iter()
            .copied()
            .enumerate()
            .map(|(i, p)| (p, i))
            .collect();
        assert_eq!(q.len(), N_C);
        assert_eq!(index.len(), N_C);
        // These equivariance checks justify conjugating a normalized B
        // vector by the regular B action, even when the corner changes.
        for (k, (_, g)) in s.pat.sym_xb.iter().enumerate() {
            let to: Perm = g[..12].try_into().unwrap();
            let inv = inverse(to);
            for c in 0..N_C {
                let sym = s.corners.sym[c][k] as usize;
                assert_eq!(bp[sym], perm(perm(inv, bp[c]), to));
            }
        }
        let cycles = (0..N_C)
            .map(|c| {
                std::array::from_fn(|m| {
                    let n = s.corners.next[c][m] as usize;
                    let p = perm(perm(bp[c], s.pat.xb_src[m]), inverse(bp[n]));
                    let changed: Vec<_> = (0..12).filter(|&j| p[j] != j as u8).collect();
                    if is_a_face((s.pat.pmove[m] / 2) as usize) {
                        assert!(changed.is_empty());
                        return Cycle::default();
                    }
                    assert_eq!(changed.len(), 3);
                    let a = changed[0] as u8;
                    let b = p[a as usize];
                    let z = p[b as usize];
                    assert_eq!(p[z as usize], a);
                    Cycle(2 * a, 2 * b, 2 * z)
                })
            })
            .collect();
        // Elements of H_A are exactly (corner permutation, four trits).
        // Exhaustively compute their distances from identity in A moves.
        let mut dist = vec![255u8; N_H];
        dist[0] = 0;
        let mut q = vec![0usize];
        let mut i = 0;
        let edge: Vec<Vec<_>> = (0..N_E)
            .map(|e| moves.iter().map(|&(_, t)| plus(e, t)).collect())
            .collect();
        while i < q.len() {
            let h = q[i];
            i += 1;
            for (k, &(m, _)) in moves.iter().enumerate() {
                let n = s.corners.next[h / N_E][m] as usize * N_E + edge[h % N_E][k];
                if dist[n] == 255 {
                    dist[n] = 1 + dist[h];
                    q.push(n);
                }
            }
        }
        let mut hist = [0usize; 12];
        for &v in &dist {
            hist[v as usize] += 1;
        }
        assert_eq!(
            hist,
            [1, 8, 48, 288, 1728, 9896, 51808, 220111, 480467, 166276, 2457, 32]
        );
        let bad: Vec<usize> = (0..N_H).filter(|&i| dist[i] > 10).collect();
        assert_eq!(q.len(), N_H);
        assert_eq!(dist.iter().max(), Some(&11));
        assert_eq!(bad.len(), 32);
        let mut corners: Vec<_> = bad.iter().map(|&h| h / N_E).collect();
        corners.sort_unstable();
        corners.dedup();
        assert_eq!(corners.len(), 2);
        // First anchor a misses a*k for k in bad. A second b still misses
        // that point iff a^-1 b = k*l^-1 for some l in bad. Precompute
        // these small overlap masks, with the bit positions relative to a.
        let mut masks: std::collections::BTreeMap<Perm, [u32; N_E]> = Default::default();
        for (i, &k) in bad.iter().enumerate() {
            for &l in &bad {
                let p = perm(bp[k / N_E], inverse(bp[l / N_E]));
                masks.entry(p).or_insert([0; N_E])[minus(k % N_E, l % N_E)] |= 1 << i;
            }
        }
        let shifts = bp
            .iter()
            .map(|&a| {
                masks
                    .keys()
                    .enumerate()
                    .map(|(i, &p)| (index[&perm(a, p)] as u16, i))
                    .collect()
            })
            .collect();
        let overlap: Vec<_> = masks.into_values().collect();
        let diff = (0..N_E)
            .map(|i| std::array::from_fn(|j| minus(j, i) as u8))
            .collect();
        progress!(
            "H_A elements {} diameter 11 bad {} corner components {} bad-pair differences {}",
            q.len(),
            bad.len(),
            corners.len(),
            overlap.iter().flatten().filter(|&&m| m != 0).count()
        );
        Self {
            dist,
            shifts,
            overlap,
            diff,
            bad,
            cycles,
        }
    }
    #[inline]
    fn common(&self, a: usize, c: u16, e: u8) -> u32 {
        for &(n, i) in &self.shifts[a / N_E] {
            if n == c {
                return self.overlap[i][self.diff[a % N_E][e as usize] as usize];
            }
        }
        0
    }
}

// The optional length-13 pass indexes the 2,489-element tail at distance >9.
// For each relative shift d store I(d) = {k in tail | d^-1 k in tail}.
// These sets together contain only 2,489^2 indices. Further hits intersect
// those lists. A cell with a previous length-12 witness keeps its 32-bit mask.
struct Relative {
    perm_id: Vec<u16>,
    ori: Vec<u8>,
    diff: Vec<u16>,
    permuted: Vec<[u8; 64]>,
    id: Vec<[u16; 64]>,
}
impl Relative {
    fn new(s: &Space) -> Self {
        let states = &s.corners.states;
        let mut ids = HashMap::new();
        for &(p, _) in states {
            let n = ids.len();
            ids.entry(p).or_insert(n);
        }
        assert_eq!(ids.len(), 360);
        let mut perm_id = vec![];
        let mut ori = vec![];
        let mut id = vec![[NO; 64]; 360];
        for (i, &(p, r)) in states.iter().enumerate() {
            let z = r.iter().rev().fold(0usize, |n, &v| 2 * n + v as usize);
            assert_eq!(id[ids[&p]][z], NO);
            id[ids[&p]][z] = i as u16;
            perm_id.push(ids[&p] as u16);
            ori.push(z as u8);
        }
        let mut diff = vec![NO; 360 * 360];
        let mut permuted = vec![[0; 64]; 360];
        for (&p, &i) in &ids {
            let mut inv = [0; 6];
            for j in 0..6 {
                inv[p[j] as usize] = j as u8;
            }
            for (&q, &j) in &ids {
                let d = std::array::from_fn(|k| inv[q[k] as usize]);
                diff[i * 360 + j] = ids[&d] as u16;
            }
            permuted[i] = std::array::from_fn(|o| {
                p.iter()
                    .rev()
                    .fold(0u8, |n, &j| 2 * n + ((o >> j) & 1) as u8)
            });
        }
        let this = Self {
            perm_id,
            ori,
            diff,
            permuted,
            id,
        };
        // Check against all generator steps before using the factored product.
        for c in 0..N_C {
            for m in 0..16 {
                assert_eq!(
                    this.corner(c, s.corners.next[c][m] as usize),
                    s.corners.next[0][m] as usize
                );
            }
        }
        this
    }
    #[inline(always)]
    fn corner(&self, a: usize, b: usize) -> usize {
        let p = self.diff[self.perm_id[a] as usize * 360 + self.perm_id[b] as usize] as usize;
        self.id[p][(self.ori[b] ^ self.permuted[p][self.ori[a] as usize]) as usize] as usize
    }
    #[inline(always)]
    fn delta(&self, g: &Group, a: usize, b: usize) -> usize {
        self.corner(a / N_E, b / N_E) * N_E + g.diff[a % N_E][b % N_E] as usize
    }
}
struct Extra {
    rel: Relative,
    bad: Vec<usize>,
    short: Vec<u32>,
    start: Vec<u32>,
    pair: Vec<u16>,
    // Filtered intersections only. Allocate on the third distinct hit
    // when there is still more than one residual.
    residual: HashMap<usize, Vec<u16>>,
    entries: usize,
}
const LONG: u32 = 2 + N_H as u32;
const SINGLE: u32 = u32::MAX; // only one distinct length-13 anchor
const FILTERED: u32 = u32::MAX - 1;
const ONE: u32 = 1 << 30; // one remaining tail index, embedded in the low bits
impl Extra {
    fn new(s: &Space, g: &Group) -> Self {
        let rel = Relative::new(s);
        let inv: Vec<_> = (0..N_H).map(|i| rel.delta(g, i, 0)).collect();
        let bad: Vec<_> = (0..N_H).filter(|&i| g.dist[i] > 9).collect();
        assert_eq!(bad.len(), 2489);
        let shift = |a, b| rel.delta(g, inv[a], inv[b]); // a b^-1
        let mut short = vec![0u32; N_H];
        for (i, &a) in g.bad.iter().enumerate() {
            for &b in &bad {
                short[shift(a, b)] |= 1 << i;
            }
        }
        let mut start = vec![0u32; N_H + 1];
        for &a in &bad {
            for &b in &bad {
                start[1 + shift(a, b)] += 1;
            }
        }
        assert_eq!(start[1..].iter().filter(|&&n| n == 0).count(), 63732);
        for i in 0..N_H {
            start[i + 1] += start[i];
        }
        let mut pos = start.clone();
        let mut pair = vec![0u16; bad.len() * bad.len()];
        for (i, &a) in bad.iter().enumerate() {
            for &b in &bad {
                let d = shift(a, b);
                pair[pos[d] as usize] = i as u16;
                pos[d] += 1;
                assert_eq!(rel.delta(g, d, a), b);
            }
        }
        assert_eq!(&pos[..N_H], &start[1..]);
        Self {
            rel,
            bad,
            short,
            start,
            pair,
            residual: HashMap::new(),
            entries: 0,
        }
    }
    #[inline]
    fn list(&self, d: usize) -> &[u16] {
        &self.pair[self.start[d] as usize..self.start[d + 1] as usize]
    }
    #[inline]
    fn visit(&mut self, g: &Group, x: usize, cell: &mut Cell, b: usize) {
        if cell.first == 0 {
            cell.first = LONG + b as u32;
            cell.miss = SINGLE;
            return;
        }
        if cell.miss == 0 {
            return;
        }
        if cell.first < LONG {
            cell.miss &= self.short[self.rel.delta(g, cell.first as usize - 2, b)];
            return;
        }
        let a = (cell.first - LONG) as usize;
        if a == b {
            return;
        }
        let d = self.rel.delta(g, a, b);
        if self.start[d] == self.start[d + 1] {
            if cell.miss == FILTERED {
                self.entries -= self.residual.remove(&x).unwrap().len();
            }
            cell.miss = 0;
            return;
        }
        if cell.miss == SINGLE {
            cell.miss = 1 + d as u32;
            return;
        }
        if cell.miss == 1 + d as u32 {
            return;
        }
        let rel = &self.rel;
        let bad = &self.bad;
        let keep = |i: u16| g.dist[rel.delta(g, d, bad[i as usize])] > 9;
        if cell.miss == FILTERED {
            let v = self.residual.get_mut(&x).unwrap();
            self.entries -= v.len();
            v.retain(|&i| keep(i));
            if v.len() > 1 {
                self.entries += v.len();
                return;
            }
            cell.miss = v.first().map_or(0, |&i| ONE + i as u32);
            self.residual.remove(&x);
        } else if cell.miss >= ONE {
            if !keep((cell.miss - ONE) as u16) {
                cell.miss = 0;
            }
        } else {
            let old = self.list((cell.miss - 1) as usize);
            let new = self.list(d);
            let mut v = vec![];
            let (mut i, mut j) = (0, 0);
            while i < old.len() && j < new.len() {
                if old[i] == new[j] {
                    v.push(old[i]);
                    i += 1;
                    j += 1;
                } else if old[i] < new[j] {
                    i += 1;
                } else {
                    j += 1;
                }
            }
            if v.len() <= 1 {
                cell.miss = v.first().map_or(0, |&i| ONE + i as u32);
            } else if v.len() == old.len() {
                // The previous list still represents the exact intersection.
            } else if v.len() == new.len() {
                cell.miss = d as u32 + 1;
            } else {
                self.entries += v.len();
                assert!(
                    self.entries < 50_000_000 && self.residual.len() < 5_000_000,
                    "sparse memory cap"
                );
                self.residual.insert(x, v);
                cell.miss = FILTERED;
            }
        }
    }
}

struct Orbit {
    labels: [u8; N_E],
    weight: u64,
}
struct Tables {
    // For each pattern configuration, all conjugations which put its
    // right-A component at the chosen representative, and the residual
    // A edge trits of that conjugated configuration.
    norm: Vec<(usize, Vec<(usize, u8)>)>,
    orbits: Vec<Orbit>,
    rename: Vec<GenMap>,
    rank: Vec<u32>,
    sym_b: Vec<Vec<u32>>,
    is_b: u16,
    can: Vec<[u16; 17]>,
}
fn conjugates(s: &Space) -> Vec<GenMap> {
    class_preserving_group()
        .iter()
        .map(|g| {
            std::array::from_fn(|m| {
                let f = face_of_normal(mat_vec(g, FACES[(s.pat.pmove[m] / 2) as usize]));
                let d = (s.pat.pmove[m] & 1) ^ u8::from(det(g) < 0);
                s.pat
                    .pmove
                    .iter()
                    .position(|&n| n == 2 * f as u8 + d)
                    .unwrap()
            })
        })
        .collect()
}
fn config_images(s: &Space, rename: &[GenMap]) -> Vec<[u16; 24]> {
    // Derive the action of all symmetries from the action on moves.
    let mut image = vec![[NO; 24]; N_Q];
    image[0] = [0; 24];
    let mut queue = vec![0];
    let mut i = 0;
    while i < queue.len() {
        let x = queue[i];
        i += 1;
        for (m, &n) in s.pat.next[x].iter().enumerate() {
            let v = std::array::from_fn(|k| s.pat.next[image[x][k] as usize][rename[k][m]]);
            if n == NO {
                assert_eq!(v, [NO; 24]);
                continue;
            }
            if image[n as usize][0] == NO {
                image[n as usize] = v;
                queue.push(n as usize);
            }
            assert_eq!(image[n as usize], v);
        }
    }
    assert_eq!(queue.len(), N_Q);
    image
}
impl Tables {
    fn new(s: &Space) -> Self {
        let rename = conjugates(s);
        let img = config_images(s, &rename);
        let ix = AeSym::new(true);
        let targets = omelettehedron::chen::relaxed::relaxed_targets(&ix);
        assert_eq!(targets.len(), 27);
        let labels: Vec<_> = s
            .pat
            .cfg
            .iter()
            .map(|&id| {
                let (xa, ep) = s.cfgs[id as usize];
                let slot = ix.index(&Coords::of(&Cube {
                    xa,
                    ep,
                    ..Cube::solved()
                }));
                targets.binary_search(&slot).unwrap() as u8
            })
            .collect();
        drop(ix);
        let mut base = vec![usize::MAX; N_Q];
        let mut trits = vec![0u8; N_Q];
        for q in 0..N_Q {
            if base[q] != usize::MAX {
                continue;
            }
            for e in 0..N_E {
                let n = walk_a(s, q, e);
                assert_eq!(base[n], usize::MAX);
                base[n] = q;
                trits[n] = e as u8;
            }
        }
        // Verify the product coordinates for the right action of A.
        for q in 0..N_Q {
            for (i, m) in a_turns(s).into_iter().enumerate() {
                for j in 0..2 {
                    let n = s.pat.next[q][m ^ j] as usize;
                    assert_eq!(base[n], base[q]);
                    assert_eq!(
                        trits[n] as usize,
                        plus(trits[q] as usize, [1, 3, 9, 27][i] * (1 + j))
                    );
                }
            }
        }
        let mut orbits = Vec::new();
        let mut ids = vec![usize::MAX; N_Q];
        let mut norm = Vec::new();
        for q in 0..N_Q {
            let root = img[q].iter().map(|&n| base[n as usize]).min().unwrap();
            if ids[root] == usize::MAX {
                ids[root] = orbits.len();
                orbits.push(Orbit {
                    labels: std::array::from_fn(|e| labels[walk_a(s, root, e)]),
                    weight: 0,
                });
            }
            let i = ids[root];
            if base[q] == q {
                orbits[i].weight += 1;
            }
            let mut ways = vec![];
            for (k, &n) in img[q].iter().enumerate() {
                let n = n as usize;
                assert_eq!(labels[n], labels[q]);
                if base[n] == root {
                    ways.push((k, trits[n]));
                }
            }
            assert!(!ways.is_empty());
            norm.push((i, ways));
        }
        assert_eq!(orbits.iter().map(|o| o.weight).sum::<u64>(), 460);
        for (i, w) in &norm {
            assert_eq!(orbits[*i].weight * w.len() as u64, 24);
        }
        progress!(
            "right-A orbits {} symmetry components {} indexed slots {}",
            460 * N_MSET,
            orbits.len(),
            orbits.len() * N_MSET
        );
        // Rank the 24-bit packed B-colour vectors by a direct lookup.
        let ms = mset();
        let mut rank = vec![u32::MAX; 1 << 24];
        for b in 0..N_MSET {
            rank[pack(ms.unrank(b as u32))] = b as u32;
        }
        let sym_b = (0..24)
            .map(|k| {
                let (f, g) = s.pat.sym_xb[k];
                (0..N_MSET)
                    .map(|b| {
                        let l = ms.unrank(b as u32);
                        rank[pack(std::array::from_fn(|i| f[l[g[i] as usize] as usize]))]
                    })
                    .collect()
            })
            .collect();
        let mut is_b = 0;
        for m in 0..16 {
            if !is_a_face((s.pat.pmove[m] / 2) as usize) {
                is_b |= 1 << m;
            }
        }
        // Exclude adjacent equal faces, and put commuting B before A.
        let can = s
            .pat
            .next
            .iter()
            .map(|row| {
                std::array::from_fn(|last| {
                    let mut mask = 0u16;
                    for m in 0..16 {
                        let f = s.pat.pmove[m] / 2;
                        if last < 16 {
                            let prev = s.pat.pmove[last] / 2;
                            if f == prev || (f + prev == 7 && is_b >> m & 1 != 0) {
                                continue;
                            }
                        }
                        if row[m] != NO {
                            mask |= 1 << m;
                        }
                    }
                    mask
                })
            })
            .collect();
        Self {
            norm,
            orbits,
            rename,
            rank,
            sym_b,
            is_b,
            can,
        }
    }
}

// first=0 if no anchor, 1 for full coverage by a short anchor,
// and 2 + h for the first 12-move anchor in right-A coordinates.
#[derive(Default, Clone, Copy)]
struct Cell {
    first: u32,
    miss: u32,
}

// Select a normal form for each consecutive block of A moves. Among
// equivalent radius-zero words, minimize length, then the sum of the
// suffix lengths after A moves, then the lexicographic move indices. Every A block
// is a BFS-tree path. If another shortest A spelling ends opposite the
// following B, commuting that turn past B would make the B earlier.
// Conjugating by any of the 24 symmetries preserves the A/B sequence, so
// the final tie breaker agrees with prefix stabilizer pruning.
// See lean/Fto/Coverage.lean for the abstract normal form argument.
// Tree children are assigned consecutive indices from first in increasing
// set-bit order of branches. Taking a B turn resets the tree cursor to 0.
#[derive(Default, Clone, Copy)]
struct TreeNode {
    first: u32,
    branches: u16,
    allowed: u16,
}
fn tree(s: &Space, g: &Group, is_b: u16) -> Vec<TreeNode> {
    let mut dirs = [0usize; 16];
    let mut commute = [0u16; 16];
    for (i, m) in a_turns(s).into_iter().enumerate() {
        for j in 0..2 {
            dirs[m ^ j] = [1, 3, 9, 27][i] * (j + 1);
            for z in 0..16 {
                if s.pat.pmove[z] / 2 + s.pat.pmove[m] / 2 == 7 {
                    commute[m ^ j] |= 1 << z;
                }
            }
        }
    }
    let mut edge = [[0usize; 16]; N_E];
    for i in 0..N_E {
        for m in 0..16 {
            edge[i][m] = plus(i, dirs[m]);
        }
    }
    let mut nodes = Vec::with_capacity(N_H);
    let mut done = vec![false; N_H];
    done[0] = true;
    let mut q = vec![0usize];
    let mut i = 0;
    while i < q.len() {
        let v = q[i];
        i += 1;
        let mut node = TreeNode {
            first: q.len() as u32,
            branches: 0,
            allowed: is_b,
        };
        for m in 0..16 {
            if dirs[m] == 0 {
                continue;
            }
            let w = s.corners.next[v / N_E][m] as usize * N_E + edge[v % N_E][m];
            if g.dist[w] < g.dist[v] {
                node.allowed &= !commute[m];
            }
            if !done[w] {
                done[w] = true;
                q.push(w);
                node.branches |= 1 << m;
            }
        }
        node.allowed |= node.branches;
        nodes.push(node);
    }
    assert_eq!(q.len(), N_H);
    nodes
}

mod excursions;
#[derive(Clone, Copy)]
struct Return {
    word: u32,
    q: u16,
    cost: u8,
}
struct Walk<'a> {
    returns: Vec<Vec<Return>>,
    repeat: bool,
    s: &'a Space,
    g: Group,
    t: Tables,
    cells: Vec<Cell>,
    extra: Option<Extra>,
    count: [u64; 13],
    n13: u64,
    tree: Vec<TreeNode>,
    last2: Vec<u16>,
    top: u8,
}
impl Walk<'_> {
    #[inline]
    fn hit(&mut self, q: usize, c: usize, b: u32, d: u8) {
        if d == 13 {
            self.n13 += 1;
            if self.n13 % 250_000_000 == 0 {
                eprintln!("length-13 anchors {}", self.n13);
            }
        } else {
            self.count[d as usize] += 1;
        }
        let (i, ways) = &self.t.norm[q];
        let v = self.t.rank[b as usize] as usize;
        for &(k, e) in ways {
            let x = *i * N_MSET + self.t.sym_b[k][v] as usize;
            let slot = &mut self.cells[x];
            if d == 13 {
                let h = N_E * self.s.corners.sym[c][k] as usize + e as usize;
                self.extra.as_mut().unwrap().visit(&self.g, x, slot, h);
            } else if d <= 11 {
                slot.first = 1;
                slot.miss = 0;
            } else if slot.first == 0 {
                slot.first = 2 + N_E as u32 * self.s.corners.sym[c][k] as u32 + e as u32;
                slot.miss = u32::MAX;
            } else if slot.miss != 0 {
                slot.miss &= self
                    .g
                    .common(slot.first as usize - 2, self.s.corners.sym[c][k], e);
            }
        }
    }
    // The third distinct axis necessarily fixes all 24-way ambiguity.
    // Track the prefix stabilizer explicitly so opposite pairs work too.
    fn walk<const DETOUR: bool>(
        &mut self,
        q: usize,
        c: usize,
        b: u32,
        d: u8,
        last: usize,
        stab: u32,
        run: usize,
    ) {
        if (self.top != 13 || d == 13) && (last == 16 || self.t.is_b >> last & 1 != 0) {
            self.hit(q, c, b, d);
        }
        if d == self.top {
            return;
        }
        let node = self.tree[run];
        if DETOUR && d + 3 <= self.top {
            for i in 0..self.returns[q].len() {
                let a = self.returns[q][i];
                if d + a.cost > self.top {
                    break;
                }
                if self.top == 13
                    && d + a.cost == 12
                    && self.t.can[a.q as usize][((a.word >> ((a.cost - 1) * 4)) & 15) as usize]
                        & self.t.is_b
                        == 0
                {
                    continue;
                }
                let first = (a.word & 15) as usize;
                if (node.allowed >> first) & 1 == 0 {
                    continue;
                }
                if last < 16 {
                    let f = self.s.pat.pmove[first] / 2;
                    let g = self.s.pat.pmove[last] / 2;
                    if f == g || f + g == 7 {
                        continue;
                    }
                }
                let (mut y, mut z) = (c, b);
                let mut m = 0;
                for j in 0..a.cost {
                    m = ((a.word >> (j * 4)) & 15) as usize;
                    z = self.g.cycles[y][m].apply(z);
                    y = self.s.corners.next[y][m] as usize;
                }
                if self.repeat {
                    self.walk::<true>(a.q as usize, y, z, d + a.cost, m, 0, 0);
                } else {
                    self.walk::<false>(a.q as usize, y, z, d + a.cost, m, 0, 0);
                }
            }
        }
        let mut moves = self.t.can[q][last] & node.allowed;
        if d + 2 == self.top {
            if self.top == 13 {
                moves &= self.last2[q];
            } else {
                moves &= self.last2[q] | self.t.is_b;
            }
        }
        if d + 1 == self.top {
            moves &= self.t.is_b;
        }
        while moves != 0 {
            let m = moves.trailing_zeros() as usize;
            moves &= moves - 1;
            let mut rem = stab;
            let mut next = 0;
            while rem != 0 {
                let k = rem.trailing_zeros() as usize;
                rem &= rem - 1;
                let n = self.t.rename[k][m];
                if m == n {
                    next |= 1 << k;
                } else {
                    moves &= !(1 << n);
                }
            }
            let q1 = self.s.pat.next[q][m] as usize;
            self.walk::<DETOUR>(
                q1,
                self.s.corners.next[c][m] as usize,
                self.g.cycles[c][m].apply(b),
                d + 1,
                m,
                next,
                if node.branches >> m & 1 == 0 {
                    0
                } else {
                    (node.first + (node.branches & ((1 << m) - 1)).count_ones()) as usize
                },
            );
        }
    }
    fn report13(&self) {
        let a = self.extra.as_ref().unwrap();
        let mut left = [0u64; 27];
        let mut total = [0u64; 27];
        let (mut full, mut partial, mut none) = (0u64, 0u64, 0u64);
        for (i, o) in self.t.orbits.iter().enumerate() {
            let mut only_one = [0u64; N_E];
            let mut absent = 0;
            for x in i * N_MSET..(i + 1) * N_MSET {
                let cell = self.cells[x];
                if cell.first == 0 {
                    none += o.weight;
                    absent += o.weight;
                    continue;
                }
                if cell.miss == 0 {
                    full += o.weight;
                    continue;
                }
                partial += o.weight;
                let long = cell.first >= LONG;
                let e = (cell.first - if long { LONG } else { 2 }) as usize % N_E;
                let mut add = |h: usize, w: u64| left[o.labels[plus(e, h % N_E)] as usize] += w;
                if !long {
                    let mut r = cell.miss;
                    while r != 0 {
                        add(self.g.bad[r.trailing_zeros() as usize], o.weight);
                        r &= r - 1;
                    }
                } else if cell.miss == SINGLE {
                    only_one[e] += o.weight;
                } else if cell.miss == FILTERED {
                    for &k in &a.residual[&x] {
                        add(a.bad[k as usize], o.weight);
                    }
                } else if cell.miss >= ONE {
                    add(a.bad[(cell.miss - ONE) as usize], o.weight);
                } else {
                    for &k in a.list((cell.miss - 1) as usize) {
                        add(a.bad[k as usize], o.weight);
                    }
                }
            }
            for (e, &n) in only_one.iter().enumerate() {
                if n != 0 {
                    for &h in &a.bad {
                        left[o.labels[plus(e, h % N_E)] as usize] += n;
                    }
                }
            }
            for &j in &o.labels {
                total[j as usize] += o.weight * (N_C * N_MSET) as u64;
                left[j as usize] += absent * N_C as u64;
            }
        }
        assert_eq!(full + partial + none, 170016000);
        if self.returns.iter().all(Vec::is_empty) {
            assert_eq!(full, 51_399_107);
            assert_eq!(partial, 21_830_890);
            assert_eq!(left.iter().sum::<u64>(), 90_349_367_946_226);
        } else {
            assert!(full >= 51_399_107 && none <= 96_786_003);
            assert!(left.iter().sum::<u64>() <= 90_349_367_946_226);
        }
        println!(
            "length-13 anchors {} sparse cells {} sparse entries {}",
            self.n13,
            a.residual.len(),
            a.entries
        );
        println!("orbit_count full_through_13 {full} partial {partial} absent {none}");
        println!("label total left_after_13");
        for j in 0..27 {
            println!("{j} {} {}", total[j], left[j]);
        }
        for (name, m) in [
            ("all", (1 << 27) - 1),
            ("selected", SELECT),
            ("extended", EXTEND),
        ] {
            let sum = |a: [u64; 27]| {
                (0..27)
                    .filter(|j| m >> j & 1 != 0)
                    .map(|j| a[j])
                    .sum::<u64>()
            };
            println!("{name} {} {}", sum(total), sum(left));
        }
    }
    fn report(&self) {
        let mut short = 0;
        let mut full12 = 0;
        let mut partial = 0;
        let mut none = 0;
        let mut total = [0u64; 27];
        let mut left11 = [0u64; 27];
        let mut left12 = [0u64; 27];
        for (i, o) in self.t.orbits.iter().enumerate() {
            let mut absent = 0;
            let mut not_short = 0;
            for v in &self.cells[i * N_MSET..(i + 1) * N_MSET] {
                if v.first == 1 {
                    short += o.weight;
                    continue;
                }
                not_short += o.weight;
                if v.first == 0 {
                    none += o.weight;
                    absent += o.weight;
                    continue;
                }
                if v.miss == 0 {
                    full12 += o.weight;
                    continue;
                }
                partial += o.weight;
                let mut r = v.miss;
                let e = (v.first as usize - 2) % N_E;
                while r != 0 {
                    let h = self.g.bad[r.trailing_zeros() as usize];
                    r &= r - 1;
                    left12[o.labels[plus(e, h % N_E)] as usize] += o.weight;
                }
            }
            for &j in &o.labels {
                total[j as usize] += o.weight * (N_MSET * N_C) as u64;
                left11[j as usize] += not_short * N_C as u64;
                left12[j as usize] += absent * N_C as u64;
            }
        }
        assert_eq!(short + full12 + partial + none, 170016000);
        println!("orbit_count short {short} full12 {full12} partial {partial} absent {none}");
        println!("label total left_after_11 left_after_12");
        for j in 0..27 {
            println!("{j} {} {} {}", total[j], left11[j], left12[j]);
        }
        for (name, m) in [
            ("all", (1 << 27) - 1),
            ("selected", SELECT),
            ("extended", EXTEND),
        ] {
            let sum = |a: [u64; 27]| {
                (0..27)
                    .filter(|j| m >> j & 1 != 0)
                    .map(|j| a[j])
                    .sum::<u64>()
            };
            println!("{name} {} {} {}", sum(total), sum(left11), sum(left12));
        }
        let mut labels = [0u64; 27];
        for line in include_str!("results/targets.txt").lines() {
            let fields: Vec<_> = line.split_whitespace().collect();
            labels[fields[0].parse::<usize>().unwrap()] =
                fields[2].parse::<u64>().unwrap() * 28740096000;
        }
        assert_eq!(total, labels);
        assert_eq!(total.iter().sum::<u64>(), 158645329920000);
        assert_eq!(left11.iter().sum::<u64>(), (170016000 - short) * N_H as u64);
        if self.top == 12 && self.returns.iter().any(|x| !x.is_empty()) {
            assert!(short >= 18_958_765 && short + full12 >= 30_849_984);
            assert!(left12.iter().sum::<u64>() <= 121_172_373_812_532);
        } else if self.top == 12 {
            assert_eq!(short, 18_958_765);
            assert_eq!(full12, 11_891_219);
            assert_eq!(partial, 9_309_108);
            assert_eq!(left12.iter().sum::<u64>(), 121_172_373_812_532);
        }
    }
}

mod device_tables;
mod recover;
mod transfer;
mod transport;
fn main() {
    match std::env::args().nth(1).as_deref() {
        Some("--fmc31") => return transfer::repair_replay::fmc31::run(),
        Some("--point-replay") => return transfer::point_replay::run(),
        Some("--probe31") => return transfer::probe31::run(),
        Some("--repair-replay" | "--rare-replay") => return transfer::repair_replay::run(),
        Some("--centre-map") => {
            // Same pullback as repair_replay::start. One permutation of
            // opposite centre sites per corner arrangement, in index order.
            use std::io::Write;
            let mut out = std::fs::File::create_new(std::env::args().nth(2).unwrap()).unwrap();
            for p in transfer::corner_inverse(space()) {
                out.write_all(&inverse(p)).unwrap();
            }
            return;
        }
        Some("--finish") => return transfer::uniform_finish::run(),
        Some("--transfer" | "--transport" | "--partial" | "--lazy" | "--spatial") => {
            return transfer::run()
        }
        Some("--physical-routes") => return recover::physical_routes(),
        Some("--requests") => return recover::prepare(false),
        Some("--finish-requests") => return recover::prepare(true),
        Some("--long-jumps") => return excursions::factor(7),
        Some("--eight-jumps") => return excursions::factor(8),
        Some("--orbit-jumps") => {
            return excursions::orbit_jumps(std::env::args().nth(2).unwrap().parse().unwrap())
        }
        Some("--recover") => return recover::replay(),
        _ => {}
    }
    if std::env::args().nth(1).as_deref() == Some("--export") {
        device_tables::write();
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("--excursions") {
        excursions::export(std::env::args().nth(2).unwrap().parse().unwrap());
        return;
    }
    let start = Instant::now();
    let top = std::env::args().nth(1).map_or(12, |x| x.parse().unwrap());
    assert!(top <= 13);
    let s = space();
    let g = Group::new(s);
    let t = Tables::new(s);
    let mut returns = vec![Vec::new(); N_Q];
    let mut detour = false;
    let repeat = std::env::args().nth(2).as_deref() == Some("--repeat");
    let use_tree = match std::env::args().nth(2).as_deref() {
        None => top == 13,
        Some("--tree") => true,
        Some("--baseline") => false,
        Some(flag @ ("--near" | "--away" | "--repeat")) => {
            detour = true;
            excursions::enumerate(5, |q, n, q1, w, b| {
                if !b || flag != "--near" {
                    assert!(t.is_b >> (w & 15) & 1 != 0 && t.is_b >> (w >> (4 * (n - 1))) & 1 != 0);
                    returns[q as usize].push(Return {
                        word: w as u32,
                        q: q1,
                        cost: n as u8,
                    });
                }
            });
            for a in &mut returns {
                a.sort_unstable_by_key(|x| (x.cost, x.word));
            }
            true
        }
        _ => panic!("usage: anchors [depth <= 13] [--tree|--baseline|--near|--away|--repeat]"),
    };
    let tree = if use_tree {
        tree(s, &g, t.is_b)
    } else {
        vec![TreeNode {
            first: 0,
            branches: 0,
            allowed: u16::MAX,
        }]
    };
    // A nonterminal penultimate move must admit at least one legal B
    // continuation. At depth <=12 a penultimate B is itself counted.

    let last2 = (0..N_Q)
        .map(|i| {
            let mut bits = 0;
            for m in 0..16 {
                let j = s.pat.next[i][m];
                if j != NO && t.can[j as usize][m] & t.is_b != 0 {
                    bits |= 1 << m;
                }
            }
            bits
        })
        .collect();
    let cells = vec![Cell::default(); t.orbits.len() * N_MSET];
    let mut w = Walk {
        repeat,
        returns,
        s,
        g,
        t,
        cells,
        count: [0; 13],
        top: top.min(12),
        extra: None,
        n13: 0,
        tree,
        last2,
    };
    eprintln!("initialized in {:?}", start.elapsed());
    if detour {
        w.walk::<true>(
            0,
            0,
            pack(Cube::solved().xb) as u32,
            0,
            16,
            (1 << 24) - 2,
            0,
        );
    } else {
        w.walk::<false>(
            0,
            0,
            pack(Cube::solved().xb) as u32,
            0,
            16,
            (1 << 24) - 2,
            0,
        );
    }
    println!("anchors by depth {:?}", w.count);
    w.report();
    if top == 13 {
        eprintln!("length-12 pass {:?}", start.elapsed());
        w.top = 13;
        w.extra = Some(Extra::new(s, &w.g));
        if detour {
            w.walk::<true>(
                0,
                0,
                pack(Cube::solved().xb) as u32,
                0,
                16,
                (1 << 24) - 2,
                0,
            );
        } else {
            w.walk::<false>(
                0,
                0,
                pack(Cube::solved().xb) as u32,
                0,
                16,
                (1 << 24) - 2,
                0,
            );
        }
        w.report13();
    }
    eprintln!("total elapsed {:?}", start.elapsed());
}
