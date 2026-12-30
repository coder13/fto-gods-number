// Exact complete-key failures, pulled back along the corner action.
// See projection_test.py for an independent enumeration of the colour orbits.
use super::*;
use omelettehedron::coord::move_tables;

const FIXED: usize = 960;
const REPS: usize = 66;
type Mask = [u64; N_C / 64];

pub(super) struct Transport {
    raw: Vec<Perm>,
    index: HashMap<Perm, u16>,
    // right factor -> product with each possible fixed starting corner on the left
    products: Vec<[u16; FIXED]>,
    colour: Vec<(u16, u16)>,
    pattern: Vec<usize>,
    failures: Vec<Mask>,
}

impl Transport {
    pub(super) fn new(s: &Space, t: &Tables, inv: &[Perm], db: &[bool]) -> Self {
        let raw: Vec<_> = inv.iter().copied().map(inverse).collect();
        let index: HashMap<_, _> = raw
            .iter()
            .enumerate()
            .map(|(i, &p)| (p, i as u16))
            .collect();
        assert_eq!(index.len(), N_C);
        let fixed = |a: usize| raw[s.corners.of_fixed[a] as usize];
        assert_eq!(fixed(0), std::array::from_fn(|i| i as u8));
        // Each move and each final change of frame multiplies on the
        // right by its image of solved. Hence so does their composition.
        let moves = &move_tables().c;
        for a in 0..FIXED {
            for m in 0..16 {
                assert_eq!(
                    fixed(moves[a][m] as usize),
                    perm(fixed(a), fixed(moves[0][m] as usize))
                );
            }
            for r in 0..12 {
                assert_eq!(fixed(r * FIXED + a), perm(fixed(a), fixed(r * FIXED)));
            }
        }
        let products = raw
            .iter()
            .map(|&p| std::array::from_fn(|a| index[&perm(fixed(a), p)]))
            .collect();

        // Enumerate orbits directly by skipping every previously seen rank.
        // Store g^-1 where xb = representative * g. A nontrivial stabilizer
        // may give several valid choices for the same rank.
        let mut colour = vec![(NO, NO); N_MSET];
        let mut ranks = Vec::new();
        for b in 0..N_MSET {
            if colour[b].0 != NO {
                continue;
            }
            let rep = (ranks.len() / N_C) as u16;
            let xb = mset().unrank(b as u32);
            for (i, &p) in inv.iter().enumerate() {
                let rank = t.rank[pack(perm(xb, p))] as usize;
                assert!(colour[rank].0 == NO || colour[rank].0 == rep);
                colour[rank] = (rep, i as u16);
                ranks.push(rank);
            }
        }
        assert_eq!(ranks.len(), REPS * N_C);
        let mut groups = HashMap::new();
        let mut failures = Vec::new();
        let pattern = t
            .norm
            .iter()
            .map(|(shape, ways)| {
                let keys: Vec<_> = ways.iter().map(|&(k, _)| k).collect();
                *groups.entry((*shape, keys.clone())).or_insert_with(|| {
                    let start = failures.len();
                    let full = &db[*shape * N_MSET..][..N_MSET];
                    for row in ranks.chunks_exact(N_C) {
                        let mut mask = [0u64; N_C / 64];
                        for (i, &rank) in row.iter().enumerate() {
                            if !keys.iter().any(|&k| full[t.sym_b[k][rank] as usize]) {
                                mask[i / 64] |= 1 << (i % 64);
                            }
                        }
                        failures.push(mask);
                    }
                    start
                })
            })
            .collect();
        assert_eq!(groups.len(), 460);
        Self {
            raw,
            index,
            products,
            colour,
            pattern,
            failures,
        }
    }

    pub(super) fn product(&self, a: usize, b: usize) -> usize {
        self.index[&perm(self.raw[a], self.raw[b])] as usize
    }

    pub(super) fn corner_products(&self, pc0: usize) -> &[u16; FIXED] {
        &self.products[pc0]
    }

    pub(super) fn intersect(
        &self,
        q: usize,
        rank: usize,
        pc0: usize,
        swap: Option<&[usize]>,
        live: &mut [u64; 15],
    ) {
        let (rep, gi) = self.colour[rank];
        // xb * pc^-1 = rep * (initial * pc0 * g^-1)^-1.
        let right = self.index[&perm(self.raw[pc0], self.raw[gi as usize])];
        let row = &self.products[right as usize];
        let mask = &self.failures[self.pattern[q] + rep as usize];
        for (block, bits) in live.iter_mut().enumerate() {
            let mut pending = *bits;
            while pending != 0 {
                let bit = pending.trailing_zeros() as usize;
                pending &= pending - 1;
                let a = block * 64 + bit;
                let i = row[swap.map_or(a, |p| p[a])] as usize;
                if mask[i / 64] >> (i % 64) & 1 == 0 {
                    *bits &= !(1 << bit);
                }
            }
        }
    }
}
