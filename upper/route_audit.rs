//! Independent route verifier. Build with rustc --edition=2021 -O route_audit.rs.
//! Arguments are pairs of .plans and .routes paths. No solver, distance
//! table or CUDA input is used to replay the ten-turn words.
use std::{
    collections::HashMap,
    fs,
    io::{Cursor, Read},
};
type Tip = [u8; 12];
type Pattern = [u8; 24];
const WIDTH: usize = 2956800;

fn take<const N: usize>(s: &mut Cursor<&[u8]>) -> [u8; N] {
    let mut x = [0; N];
    s.read_exact(&mut x).unwrap();
    x
}

fn inverse(p: Tip) -> Tip {
    let mut inv = [255; 12];
    for (i, v) in p.into_iter().enumerate() {
        inv[v as usize] = i as u8
    }
    assert!(inv.iter().all(|&i| i < 12));
    inv
}

fn compose<const N: usize>(a: &[u8; N], b: &[u8; N]) -> [u8; N] {
    b.map(|j| a[j as usize])
}

#[derive(Clone, Copy)]
pub struct Motion {
    sites: Pattern,
    corner: Tip,
    centres: Tip,
}

impl Motion {
    fn then(&self, m: &Self) -> Self {
        Self {
            sites: compose(&self.sites, &m.sites),
            corner: compose(&self.corner, &m.corner),
            centres: compose(&self.centres, &m.centres),
        }
    }

    pub fn gather(&self) -> Tip {
        let mut d = [0; 12];
        for j in 0..12 {
            d[self.corner[j] as usize] = self.centres[j]
        }
        d
    }
}

pub struct Chart {
    order: Tip,
    triples: Tip,
    centres: Vec<Tip>,
    masks: Vec<usize>,
    words: Vec<Vec<Motion>>,
    targets: HashMap<Pattern, bool>,
}

impl Chart {
    pub fn new() -> Self {
        let bytes = fs::read("route-map.bin").unwrap();
        let mut s = Cursor::new(bytes.as_slice());
        assert_eq!(&take::<4>(&mut s), b"FTR1");
        let order = take(&mut s);
        let triples = take(&mut s);
        let centres = (0..1396).map(|_| take(&mut s)).collect();
        let moves = (0..16)
            .map(|_| {
                let m = Motion {
                    sites: take(&mut s),
                    corner: take(&mut s),
                    centres: take(&mut s),
                };
                inverse(m.corner);
                inverse(m.centres);
                let mut v = m.sites;
                v.sort_unstable();
                assert_eq!(v, std::array::from_fn(|j| j as u8));
                m
            })
            .collect::<Vec<_>>();
        let mut targets = HashMap::with_capacity(447120);
        for _ in 0..447120 {
            let t = take(&mut s);
            let [f] = take(&mut s);
            assert!(f <= 1 && targets.insert(t, f == 1).is_none());
        }
        assert_eq!(s.position() as usize, bytes.len());
        assert_eq!(targets.values().filter(|&&v| v).count(), 209952);
        let masks = (0usize..4096).filter(|i| i.count_ones() == 3).collect();
        let mut words = vec![vec![], moves];
        for l in 2..=4 {
            let mut row = Vec::with_capacity(1 << (4 * l));
            for v in &words[l - 1] {
                for m in &words[1] {
                    row.push(v.then(m))
                }
            }
            words.push(row);
        }
        Self {
            order,
            triples,
            centres,
            masks,
            words,
            targets,
        }
    }

    // SeedGraph.rep. Remove one triple at a time in the order from
    // EdgeCodec. Restore the last reversal from total parity.
    pub fn start(&self, slot: usize) -> Pattern {
        let mut v = [0; 24];
        v[12..].copy_from_slice(&self.centres[slot / WIDTH]);
        let mut positions = self.order;
        let mut rank = slot % WIDTH / 8;
        let mut odd = 1;
        for (f, radix) in [220, 84, 20, 1].into_iter().enumerate() {
            let mask = self.masks[rank % radix];
            rank /= radix;
            let mut picked = [0; 3];
            let mut n = 0;
            for j in 0..12 - 3 * f {
                if mask >> j & 1 == 1 {
                    picked[n] = positions[j];
                    n += 1;
                    odd ^= j & 1;
                } else {
                    positions[j - n] = positions[j]
                }
            }
            assert_eq!(n, 3);
            odd ^= 1;
            let flip = if f < 3 { slot >> f & 1 } else { odd };
            odd ^= flip;
            for j in 0..3 {
                v[picked[j] as usize - 24] =
                    self.triples[3 * f + if flip == 0 { j } else { (3 - j) % 3 }];
            }
        }
        assert_eq!((rank, odd), (0, 0));
        v
    }

    pub fn word(&self, w: u64) -> Motion {
        self.words[4][(w >> 24) as usize]
            .then(&self.words[4][(w >> 8) as usize & 65535])
            .then(&self.words[2][w as usize & 255])
    }

    pub fn reaches(&self, start: &Pattern, m: &Motion, short: bool) -> bool {
        matches!(self.targets.get(&compose(start,&m.sites)), Some(&flag) if !short || flag)
    }

    pub fn verify(&self, plan: &Plan, bytes: &[u8]) -> usize {
        let mut s = Cursor::new(bytes);
        let mut count = 0;
        for (slot, ds) in &plan.rows {
            let u = self.start(*slot);
            for &d in ds {
                let w = take::<5>(&mut s)
                    .iter()
                    .fold(0u64, |a, &v| 256 * a + v as u64);
                let m = self.word(w);
                assert_eq!(m.gather(), d, "slot {slot} word {w:010x}");
                assert!(
                    self.reaches(&u, &m, plan.short),
                    "slot {slot} word {w:010x}"
                );
                count += 1;
            }
        }
        assert_eq!(s.position() as usize, bytes.len());
        count
    }
}

pub struct Plan {
    pub short: bool,
    pub rows: Vec<(usize, Vec<Tip>)>,
}
impl Plan {
    pub fn read(name: &str) -> Self {
        let bytes = fs::read(name).unwrap();
        let mut s = Cursor::new(bytes.as_slice());
        assert_eq!(&take::<4>(&mut s), b"PLS1");
        let n = u32::from_le_bytes(take(&mut s)) as usize;
        let failures = u32::from_le_bytes(take(&mut s)) as usize;
        assert!(matches!(failures, 78975 | 170783));
        let short = failures == 78975;
        s.set_position((12 + 4 * failures + 960 * 12) as u64);
        let mut rows = Vec::with_capacity(n);
        for _ in 0..n {
            let slot = u32::from_le_bytes(take(&mut s)) as usize;
            let len = u32::from_le_bytes(take(&mut s)) as usize;
            assert!(len <= if short { 20 } else { 32 });
            let mut ds = Vec::with_capacity(len);
            if len > 0 {
                let first = inverse(take(&mut s));
                ds.push(first);
                for _ in 1..len {
                    let rel = take(&mut s);
                    inverse(rel);
                    ds.push(compose(&first, &rel));
                }
            }
            rows.push((slot, ds));
        }
        assert_eq!(s.position() as usize, bytes.len());
        Self { short, rows }
    }
}

#[allow(dead_code)]
fn main() {
    let chart = Chart::new();
    let args: Vec<_> = std::env::args().skip(1).collect();
    assert!(!args.is_empty() && args.len() % 2 == 0);
    for a in args.chunks_exact(2) {
        let p = Plan::read(&a[0]);
        let count = chart.verify(&p, &fs::read(&a[1]).unwrap());
        println!("{} slots {} routes {count}", a[0], p.rows.len());
    }
}
