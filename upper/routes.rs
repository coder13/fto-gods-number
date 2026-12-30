// Resolve the thin end of the two-sided route histogram. This is run on the
// CPU using the original GPU mask files, joint orbit data and phase-1 table.
//
// A terminal fingerprint keeps the move effect on corners and all edge
// positions, plus the final selected centre colours. If these differ, the
// resulting fixed-corner positions differ for every legal completion of the
// source projection. Opposite-centre effects are discarded conservatively.
// Treat the two checkerboards separately even if a terminal lies in both.
use omelettehedron::{
    chen::relaxed::relaxed_targets,
    coord::{move_tables, mset, Coords, N_ECOSET},
    cube::Cube,
    prune::Table2,
    sym::{edge_syms, syms},
    tables::{AeIndex, AeSym},
};
use rayon::prelude::*;
use std::{
    collections::{HashMap, HashSet},
    fs,
    io::{BufReader, Read},
    path::Path,
};
const LIMIT: usize = 12;
const DEEP: usize = 32;
const DIM: usize = 2 * DEEP + 1;
const ZERO: [usize; 3] = [4121835715, 4124943795, 4127405819];
const TEN: u32 = 76929280;
type Pair = (u16, u32, [u8; 12]);
struct Reach {
    endpoints: HashSet<Pair>,
    words: u64,
    bits: u32,
}
struct Search<'a> {
    ix: &'a AeSym,
    t: &'a Table2,
    goals: &'a [usize],
    limit: usize,
}
impl Search<'_> {
    fn visit(&self, x: Coords, p: Cube, d: u8, r: &mut Reach) {
        if d == 0 {
            let slot = self.ix.index(&x);
            r.bits |= 1 << self.goals.binary_search(&slot).unwrap();
            r.words += 1;
            assert_eq!(mset().rank(&p.xa), x.a);
            r.endpoints.insert((x.c, x.a, p.ep));
            return;
        }
        for m in 0..16 {
            let y = move_tables().apply(&x, m);
            if self.t.get(self.ix.index(&y)) == (d - 1) % 3 {
                self.visit(y, p.apply(m), d - 1, r);
                if self.limit != LIMIT && r.endpoints.len() > self.limit {
                    return;
                }
            }
        }
    }
    fn count(&self, slot: usize, mask: u32) -> (usize, u64) {
        let (a, e, ebits) = self.ix.decode(slot);
        let mut r = Reach {
            endpoints: HashSet::new(),
            words: 0,
            bits: 0,
        };
        let p = Cube {
            xa: mset().unrank(a),
            ..Cube::solved()
        };
        let x = Coords {
            a,
            e,
            ebits,
            c: Coords::of(&p).c,
            b: 0,
        };
        self.visit(x, p, 10, &mut r);
        assert_eq!(r.bits & !mask, 0);
        if self.limit == LIMIT || r.endpoints.len() <= self.limit {
            assert_eq!(r.bits, mask);
        }
        assert!(r.endpoints.len() >= mask.count_ones() as usize);
        (r.endpoints.len(), r.words)
    }
}
type Counts = [[[u64; DIM]; 2]; 2];
struct Orbit {
    size: u64,
    links: [usize; 81],
    count: Counts,
}
fn main() {
    // For --deep retain all short rows exactly. A longer row needs only
    // 33 distinct witnesses, so the remaining branches can be skipped.
    let deep = std::env::args().any(|a| a == "--deep");
    let args: Vec<_> = std::env::args().collect();
    let extended = args.iter().position(|a| a == "--extended").map(|i| {
        let k = args[i + 1].parse::<usize>().unwrap();
        assert!(!deep && (DEEP + 1..DIM).contains(&k));
        k
    });
    let limit = extended.unwrap_or(if deep { DEEP } else { LIMIT });
    let ix = AeSym::new(true);
    let goals = relaxed_targets(&ix);
    let t = Table2::load(Path::new("phase1.bin"), ix.size()).unwrap();
    let s = Search {
        ix: &ix,
        t: &t,
        goals: &goals,
        limit,
    };
    let mut file = BufReader::new(fs::File::open("joint.bin").unwrap());
    let mut read = || {
        let mut a = [0u8; 4];
        file.read_exact(&mut a).unwrap();
        u32::from_le_bytes(a)
    };
    let n = read() as usize;
    assert_eq!(n, 10568);
    let mut totals = Vec::new();
    let mut orbits: Vec<Orbit> = (0..n)
        .map(|_| {
            let size = read() as u64;
            let k = read();
            let mut count = 0;
            for _ in 0..k {
                read();
                count += read() as u64;
            }
            totals.push(count);
            let links = std::array::from_fn(|_| read() as usize);
            Orbit {
                size,
                links,
                count: [[[0; DIM]; 2]; 2],
            }
        })
        .collect();
    assert_eq!(file.read(&mut [0]).unwrap(), 0);
    let mut oid = vec![usize::MAX; N_ECOSET];
    let mut id = 0;
    for i in 0..N_ECOSET {
        if oid[i] != usize::MAX {
            continue;
        }
        let (_, e, b) = ix.decode(i);
        let mut count = 0;
        for &(g, t) in &syms().pairs {
            let (f, h) = edge_syms().apply_e(g as usize, t as usize, e, b);
            let j = f as usize * 8 + (h & 7) as usize;
            if oid[j] == usize::MAX {
                oid[j] = id;
                count += 1;
            }
            assert_eq!(oid[j], id);
        }
        assert_eq!(orbits[id].size, count);
        id += 1;
    }
    assert_eq!(n, id);
    // Up to 2*DEEP, every feasible pair has at least one side in the
    // original table (including the three distance-11 slots at cost 0).
    let mut known = HashMap::new();
    let mut caps = vec![limit; n];
    if extended.is_some() {
        let mut minima = vec![DEEP + 1; n];
        for slot in ZERO {
            minima[oid[slot % N_ECOSET]] = 0;
        }
        for line in fs::read_to_string("thin32.txt").unwrap().lines() {
            let (slot, cost) = line.split_once(' ').unwrap();
            let slot = slot.parse::<usize>().unwrap();
            let cost = cost.parse::<usize>().unwrap();
            assert!((1..=DEEP).contains(&cost));
            assert!(known.insert(slot, cost).is_none());
            let m = &mut minima[oid[slot % N_ECOSET]];
            *m = (*m).min(cost);
        }
        assert_eq!(known.len(), 24623);
        for (i, o) in orbits.iter().enumerate() {
            // The same cap must apply when the two sides are reversed.
            assert!(o.links.iter().all(|&j| orbits[j].links.contains(&i)));
            caps[i] = limit - o.links.iter().map(|&j| minima[j]).min().unwrap();
        }
        eprintln!(
            "{} eligible edge orbits",
            caps.iter().filter(|&&c| c > DEEP).count()
        );
    }
    let mut weight = vec![0u64; ix.cls.rep.len()];
    for &c in ix.cls.sym.iter() {
        weight[(c & 65535) as usize] += 1;
    }
    if args.iter().any(|x| x == "--minimum") {
        // The joint file counts all centre choices per edge.  The complete
        // short table splits off each exact signature count through 32.
        // Bucket 33 includes every larger count.
        let mut hist = vec![[0u64; DEEP + 2]; n];
        let mut seen = HashSet::new();
        for (id, cost) in ZERO.into_iter().map(|id| (id, 0)).chain(
            fs::read_to_string("thin32.txt")
                .unwrap()
                .lines()
                .map(|line| {
                    let (i, w) = line.split_once(' ').unwrap();
                    let cost: usize = w.parse().unwrap();
                    assert!((1..=DEEP).contains(&cost));
                    (i.parse::<usize>().unwrap(), cost)
                }),
        ) {
            assert!(seen.insert(id));
            hist[oid[id % N_ECOSET]][cost] += weight[id / N_ECOSET];
        }
        assert_eq!(seen.len(), 24626);
        for (i, h) in hist.iter_mut().enumerate() {
            for x in h.iter_mut() {
                assert_eq!(*x % orbits[i].size, 0);
                *x /= orbits[i].size;
            }
            let sum = h.iter().sum::<u64>();
            assert!(sum <= totals[i]);
            h[DEEP + 1] = totals[i] - sum;
        }
        let mut matrix = [[0u64; DEEP + 2]; DEEP + 2];
        for (i, o) in orbits.iter().enumerate() {
            let mut opposite = [0u64; DEEP + 2];
            for &j in &o.links {
                for (a, b) in opposite.iter_mut().zip(hist[j]) {
                    *a += b;
                }
            }
            for (u, &a) in hist[i].iter().enumerate() {
                if a == 0 {
                    continue;
                }
                for (v, &b) in opposite.iter().enumerate() {
                    matrix[u][v] += 960 * o.size * a * b;
                }
            }
        }
        let mut sum = 0;
        println!("minimum equal unequal cumulative");
        for i in 0..=DEEP + 1 {
            for j in 0..i {
                assert_eq!(matrix[i][j], matrix[j][i]);
            }
            let equal = matrix[i][i];
            let unequal = 2 * matrix[i][i + 1..].iter().sum::<u64>();
            sum += equal + unequal;
            println!("{i} {equal} {unequal} {sum}");
            if i == 0 {
                assert_eq!((equal, unequal), (138240, 41153495040));
            }
        }
        assert_eq!(sum, 1155720372584474880);
        return;
    }
    let data: Vec<_> = (0..4)
        .map(|j| fs::read(format!("mask{j}.bin")).unwrap())
        .collect();
    assert_eq!(data[0].len(), 5 * 25085166);
    let mut thin = String::new();
    let mut reused = 0;
    let mut searched = 0;
    let mut sampled = 0;
    let mut paths = 0;
    let clocks = std::time::Instant::now();
    let size = data[0].len() / 5;
    for first in (0..size).step_by(262144) {
        let stop = (first + 262144).min(size);
        let batch: Vec<_> = (first..stop)
            .into_par_iter()
            .map(|k| {
                let row = &data[0][5 * k..5 * k + 5];
                let mask = u32::from_le_bytes([row[4], data[1][k], data[2][k], data[3][k]]);
                let z = mask.count_ones() as usize;
                assert!(z > 0);
                if z > limit {
                    return None;
                }
                let slot = u32::from_le_bytes(row[..4].try_into().unwrap()) as usize;
                let (len, w) = if extended.is_some() {
                    let cap = caps[oid[slot % N_ECOSET]];
                    if let Some(&cost) = known.get(&slot) {
                        assert!(cost >= z);
                        (cost, 0)
                    } else if cap <= DEEP {
                        (DIM, 0)
                    } else {
                        let (cost, words) = Search { limit: cap, ..s }.count(slot, mask);
                        assert!(cost > DEEP);
                        (if cost <= cap { cost } else { DIM }, words)
                    }
                } else {
                    s.count(slot, mask)
                };
                Some((slot, mask, z, len, w))
            })
            .collect();
        for (slot, mask, z, len, w) in batch.into_iter().flatten() {
            if extended.is_some() {
                reused += usize::from(len <= DEEP);
                searched += usize::from(w > 0);
            } else if z == 1 {
                println!(
                    "singleton {slot} label {} words {w} endpoints {len}",
                    mask.trailing_zeros()
                );
            }
            let o = &mut orbits[oid[slot % N_ECOSET]];
            let v = weight[slot / N_ECOSET];
            let selected = usize::from(mask & TEN != 0);
            o.count[0][selected][z] += v;
            if len <= limit {
                o.count[1][selected][len] += v;
                thin.push_str(&format!("{slot} {len}\n"));
            }
            sampled += 1;
            paths += w;
        }
        if deep || extended.is_some() {
            eprintln!(
                "{stop}/{size} slots in {:.1}s",
                clocks.elapsed().as_secs_f64()
            );
        }
    }
    for slot in ZERO {
        let o = &mut orbits[oid[slot % N_ECOSET]];
        for j in 0..2 {
            o.count[j][0][0] += weight[slot / N_ECOSET];
        }
    }
    if extended.is_some() {
        assert_eq!(reused, known.len());
        println!("scanned {sampled} reused {reused} recomputed {searched} slots and {paths} shortest words");
    } else {
        println!("recomputed {sampled} slots and {paths} shortest words");
    }
    for o in &mut orbits {
        for x in o.count.iter_mut().flatten().flatten() {
            assert_eq!(*x % o.size, 0);
            *x /= o.size;
        }
    }
    let mut total: Counts = [[[0; DIM]; 2]; 2];
    for o in &orbits {
        let mut opposite: Counts = [[[0; DIM]; 2]; 2];
        for &j in &o.links {
            for m in 0..2 {
                for k in 0..2 {
                    for l in 0..DIM {
                        opposite[m][k][l] += orbits[j].count[m][k][l];
                    }
                }
            }
        }
        for m in 0..2 {
            for i in 0..2 {
                for j in 0..2 {
                    for k in 0..DIM {
                        for l in 0..DIM - k {
                            total[m][i | j][k + l] +=
                                960 * o.size * o.count[m][i][k] * opposite[m][j][l];
                        }
                    }
                }
            }
        }
    }
    let prior = extended.map(|_| fs::read_to_string("routes32.log").unwrap());
    let mut rows = prior
        .as_deref()
        .unwrap_or("")
        .lines()
        .skip_while(|l| !l.starts_with("pairs "))
        .skip(1);
    let mut count = [0; 2];
    println!("pairs by_labels by_endpoints endpoints_after_direct_filter");
    for i in 0..=limit {
        let a = total[0][0][i] + total[0][1][i];
        let b = total[1][0][i] + total[1][1][i];
        println!("{i} {a} {b} {}", total[1][1][i]);
        if extended.is_some() && i <= DEEP {
            assert_eq!(
                rows.next().unwrap(),
                format!("{i} {a} {b} {}", total[1][1][i])
            );
        }
        count[0] += a;
        count[1] += b;
        assert!(count[0] >= count[1]);
        if i == DEEP {
            assert_eq!(count[0], 24_218_827_997_126_400);
        }
        if i == LIMIT {
            assert_eq!(count, [6524248320, 2833920]);
        }
    }
    assert_eq!(total[1][0][0], 138240);
    if deep || extended.is_some() {
        assert_eq!(sampled, 25085166);
        println!("through {limit} by_endpoints {}", count[1]);
    }
    fs::write(
        if limit > LIMIT {
            format!("thin{limit}.txt")
        } else {
            "thin.txt".into()
        },
        thin,
    )
    .unwrap();
}
