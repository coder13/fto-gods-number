//! Expand the uniform misses in all orientations, then use the actual
//! normalization list of each lifted endpoint. See UNIFORM_REFINE.md.
use super::*;

struct Route {
    relative: Perm,
    patterns: [usize; 81],
}

fn lift(base: Cube, mut e: usize) -> Cube {
    let tp = triple_pieces();
    let mut relabel = [0; 12];
    for row in tp.iter() {
        for i in 0..3 {
            relabel[row[i] as usize] = row[(i + e % 3) % 3];
        }
        e /= 3;
    }
    Cube {
        ep: base.ep.map(|v| relabel[v as usize]),
        ..base
    }
}

pub(super) struct Refiner<'a> {
    a: &'a [u32],
    norm: usize,
    rank: usize,
    sym: usize,
    complete: Vec<u32>,
    rotations: Vec<usize>,
    inv: &'a [Perm],
    s: &'a Space,
}

impl<'a> Refiner<'a> {
    pub(super) fn new(
        a: &'a [u32],
        b: &[u32],
        norm: usize,
        rank: usize,
        sym: usize,
        inv: &'a [Perm],
        s: &'a Space,
    ) -> Self {
        // One bit per complete shape at each normalized rank.
        let mut complete = vec![0u32; N_MSET];
        for q in 0..27 {
            for i in 0..N_MSET {
                if b[4 * (q * N_MSET + i)] == 0 {
                    complete[i] |= 1 << q;
                }
            }
        }
        let rotations: Vec<_> = s
            .pat
            .sym_xb
            .iter()
            .enumerate()
            .filter_map(|(j, &(f, g))| {
                let k: Perm = g[..12].try_into().unwrap();
                if !inv.contains(&k) {
                    return None;
                }
                let mut colours = f[..4].to_vec();
                colours.sort_unstable();
                assert_eq!(colours, [0, 1, 2, 3]);
                // Verify the rank action used to unfold all inverse corners.
                for i in 0..N_MSET {
                    let x = mset().unrank(i as u32);
                    let raw = pack(perm(x, k).map(|v| f[v as usize]));
                    assert_eq!(a[rank + raw], a[sym + j * N_MSET + i]);
                }
                Some(j)
            })
            .collect();
        assert_eq!(rotations.len(), 12);
        Self {
            a,
            norm,
            rank,
            sym,
            complete,
            rotations,
            inv,
            s,
        }
    }

    fn route(&self, base: Cube, first: Perm) -> Route {
        let mut relative = None;
        let patterns = std::array::from_fn(|e| {
            let y = lift(base, e);
            let cfg = self.s.id(&y).unwrap();
            let q = self.s.pat.of_cfg[cfg as usize] as usize;
            let r = self.s.rot[cfg as usize] as usize;
            let mut pad = [0; 16];
            pad[..12].copy_from_slice(&y.xb);
            let pre = self.s.pattern_xb(cfg, &pad)[..12].try_into().unwrap();
            let pc = self.s.corners.of_fixed[r * 960 + corners().id(&y) as usize] as usize;
            let h = perm(first, perm(pre, self.inv[pc]));
            assert_eq!(*relative.get_or_insert(h), h);
            let offset = self.norm + 58 * q;
            let header = self.a[offset];
            assert!(header >> 8 < 27 && (1..=24).contains(&(header & 255)));
            offset
        });
        Route {
            relative: relative.unwrap(),
            patterns,
        }
    }

    // Each surviving lift must miss every normalizer on this route.
    fn failures(&self, route: &Route, rank: usize, mut pending: u128) -> u128 {
        let mut misses = 0;
        while pending != 0 {
            let e = pending.trailing_zeros() as usize;
            pending &= pending - 1;
            let p = route.patterns[e];
            let header = self.a[p];
            let shape = header >> 8;
            let count = (header & 255) as usize;
            if self.a[p + 1..=p + count].iter().all(|&entry| {
                let k = (entry >> 8) as usize;
                let key = self.a[self.sym + k * N_MSET + rank] as usize;
                self.complete[key] >> shape & 1 == 0
            }) {
                misses |= 1u128 << e;
            }
        }
        misses
    }

    // Cross-check one survivor per slot by reconstructing its arbitrary
    // B colours and inverse corner, without the conjugated permutations
    // or the orientation rank lookup used by the fast path.
    fn direct(&self, out: &[Cube], x: Perm, ci: Perm) -> [u128; 12] {
        std::array::from_fn(|j| {
            let (f, g) = self.s.pat.sym_xb[self.rotations[j]];
            let x = x.map(|v| f[v as usize]);
            let full_ci = perm(ci, g[..12].try_into().unwrap());
            let mut failed = 0;
            for e in 0..81 {
                let hit = out.iter().any(|&base| {
                    let y = lift(base, e);
                    let cfg = self.s.id(&y).unwrap();
                    let mut xb = [0; 16];
                    xb[..12].copy_from_slice(&perm(x, y.xb));
                    let xb = self.s.pattern_xb(cfg, &xb)[..12].try_into().unwrap();
                    let r = self.s.rot[cfg as usize] as usize;
                    let pc = self.s.corners.of_fixed[960 * r + corners().id(&y) as usize] as usize;
                    let packed = pack(perm(xb, perm(self.inv[pc], full_ci)));
                    let rank = self.a[self.rank + packed] as usize;
                    let p = self.norm + 58 * self.s.pat.of_cfg[cfg as usize] as usize;
                    let h = self.a[p];
                    (1..=h as usize & 255).any(|i| {
                        let k = (self.a[p + i] >> 8) as usize;
                        let index = self.a[self.sym + k * N_MSET + rank] as usize;
                        self.complete[index] >> (h >> 8) & 1 != 0
                    })
                });
                if !hit {
                    failed |= 1u128 << e;
                }
            }
            failed
        })
    }

    // Recover each physical start in the fixed-corner frame. A bit
    // denotes one edge lift in one unfolded orientation. Never deduplicate
    // repeated starts when reconciling the count against the sieve.
    fn export(
        &self,
        file: &mut BufWriter<File>,
        slot: usize,
        base: Cube,
        x: Perm,
        ci: Perm,
        live: [u128; 12],
    ) -> u64 {
        let mut written = 0;
        for (j, mut mask) in live.into_iter().enumerate() {
            if mask == 0 {
                continue;
            }
            let (f, g) = self.s.pat.sym_xb[self.rotations[j]];
            let xb = x.map(|v| f[v as usize]);
            let full_ci = perm(ci, g[..12].try_into().unwrap());
            let pc = self.inv.iter().position(|&a| a == full_ci).unwrap();
            let (cp, co) = self.s.corners.states[pc];
            let frame = self
                .s
                .corners
                .of_fixed
                .iter()
                .position(|&a| a as usize == pc)
                .unwrap();
            let rot = omelettehedron::cube::defs()
                .sm
                .whole(&omelettehedron::geometry::rotation_group()[frame / 960]);
            while mask != 0 {
                let e = mask.trailing_zeros() as usize;
                mask &= mask - 1;
                let raw = Cube {
                    cp,
                    co,
                    xb,
                    ..lift(base, e)
                }
                .to_stickers();
                let mut norm = raw;
                for k in 0..72 {
                    norm[rot[k]] = raw[k];
                }
                let orig = Cube::from_stickers(&norm).unwrap();
                assert_eq!(corners().id(&orig) as usize, frame % 960);
                assert_eq!(orig.to_stickers(), norm);
                assert!(norm.iter().all(|&x| x < 8));
                writeln!(
                    file,
                    "{slot} {}",
                    std::str::from_utf8(&norm.map(|v| v + b'0')).unwrap()
                )
                .unwrap();
                written += 1;
            }
        }
        written
    }
    pub(super) fn run(
        &self,
        slot: usize,
        base: Cube,
        first: Perm,
        out: &[Cube],
        survivors: &[(usize, Vec<u64>)],
        rem: usize,
        residual: &mut Option<BufWriter<File>>,
    ) {
        let now = Instant::now();
        let mut total = 0u64;
        let mut written = 0u64;
        let mut checked = 0;
        let mut tested = 0u64;
        let mut remain = 0u64;
        let mut histogram = [0u64; 12];
        if !survivors.is_empty() {
            // Keep repeated D: their actual terminal patterns may differ.
            let mut routes: Vec<_> = out.iter().map(|&y| self.route(y, first)).collect();
            routes
                .sort_by_key(|route| !SHORT.contains(&((self.a[route.patterns[0]] >> 8) as usize)));
            for (u, row) in survivors {
                for (block, &word) in row.iter().enumerate() {
                    let mut word = word;
                    while word != 0 {
                        let idx = 64 * block + word.trailing_zeros() as usize;
                        word &= word - 1;
                        let ci = self.inv[self.s.corners.of_fixed[*u] as usize];
                        let c = inverse(ci);
                        let z = mset().unrank(idx as u32);
                        let mut live = [(1u128 << 81) - 1; 12];
                        for route in &routes {
                            let key = perm(z, perm(perm(c, route.relative), ci));
                            let rank = self.a[self.rank + pack(key)] as usize;
                            let mut any = false;
                            for (bits, &k) in live.iter_mut().zip(&self.rotations) {
                                if *bits == 0 {
                                    continue;
                                }
                                // Unfold each orientation separately, before applying
                                // shape normalization. No shape invariance assumed.
                                let rotated = self.a[self.sym + k * N_MSET + rank] as usize;
                                tested += bits.count_ones() as u64;
                                *bits = self.failures(route, rotated, *bits);
                                any |= *bits != 0;
                            }
                            if !any {
                                break;
                            }
                        }
                        if checked == 0 || (residual.is_some() && live.iter().any(|&v| v != 0)) {
                            let x = perm(perm(z, c), first);
                            assert_eq!(live, self.direct(out, x, ci));
                            if let Some(file) = residual.as_mut() {
                                written += self.export(file, slot, base, x, ci, live);
                            }
                        }
                        checked += 1;
                        for (hist, bits) in histogram.iter_mut().zip(live) {
                            *hist += bits.count_ones() as u64;
                            remain += u64::from(bits != 0);
                            total += bits.count_ones() as u64;
                        }
                    }
                }
            }
        }
        assert_eq!(checked, rem);
        if residual.is_some() {
            assert_eq!(written, total);
        }
        eprintln!("slot {slot} refine {:?}", now.elapsed());
        println!("slot {slot} refine words {} oriented pairs {} lift tests {tested} unresolved pairs {remain} unresolved triples {total} per orientation {:?}",out.len(),12*checked,histogram);
    }
}
