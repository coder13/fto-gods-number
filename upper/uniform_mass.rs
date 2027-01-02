//! Conditional mass of passed depth-ten slots. See UNIFORM_MASS.md.
//! From data/upper, pass a text file of decimal slot IDs, one per line.
use omelettehedron::{
    coord::{mset, N_ECOSET},
    sym::{edge_syms, syms},
    tables::{AeIndex, AeSym},
};
use std::{
    collections::HashMap,
    fs::{self, File},
    io::{BufRead, BufReader, Read},
};
const ELEVEN: [u32; 3] = [4121835715, 4124943795, 4127405819];
const N: usize = 25_085_166;
const OTHER: usize = 49;
const DIM: usize = 2 * (OTHER + 1);
type Counts = [u64; DIM];
struct Orbit {
    size: u64,
    depth10: u64,
    long10: u64,
    depth11: u64,
    links: [usize; 81],
    hist: Counts,
}

fn read_joint() -> Vec<Orbit> {
    let mut f = BufReader::new(File::open("joint.bin").unwrap());
    let mut get = || {
        let mut b = [0; 4];
        f.read_exact(&mut b).unwrap();
        u32::from_le_bytes(b)
    };
    let n = get() as usize;
    assert_eq!(n, 10568);
    let orbits = (0..n)
        .map(|_| {
            let size = get() as u64;
            let mut depth10 = 0;
            let mut long10 = 0;
            let mut depth11 = 0;
            for _ in 0..get() {
                let mask = get();
                let count = get() as u64;
                if mask == 0 {
                    depth11 += count;
                } else {
                    depth10 += count;
                    if mask & 526334 == 0 {
                        long10 += count;
                    }
                }
            }
            let links = std::array::from_fn(|_| get() as usize);
            Orbit {
                size,
                depth10,
                long10,
                depth11,
                links,
                hist: [0; DIM],
            }
        })
        .collect();
    assert_eq!(f.read(&mut [0]).unwrap(), 0);
    orbits
}

fn moved_edge(e: u32, b: u8, g: u8, t: u8) -> usize {
    let (f, h) = edge_syms().apply_e(g as usize, t as usize, e, b);
    f as usize * 8 + (h & 7) as usize
}

fn edge_ids(ix: &AeSym, orbits: &[Orbit]) -> Vec<usize> {
    let mut oid = vec![usize::MAX; N_ECOSET];
    let mut id = 0;
    for i in 0..N_ECOSET {
        if oid[i] != usize::MAX {
            continue;
        }
        let (_, e, b) = ix.decode(i);
        let mut size = 0;
        for &(g, t) in &syms().pairs {
            let j = moved_edge(e, b, g, t);
            if oid[j] == usize::MAX {
                size += 1;
                oid[j] = id;
            }
            assert_eq!(oid[j], id);
        }
        assert_eq!(orbits[id].size, size);
        id += 1;
    }
    assert_eq!(orbits.len(), id);
    oid
}

// x is a canonical centre representative paired with one edge. The
// stabilizer can change the latter even though x's centre is fixed.
fn images(ix: &AeSym, id: u32, mut process: impl FnMut(u32)) {
    let c = id as usize / N_ECOSET;
    let (_, e, b) = ix.decode(id as usize);
    for &(g, t) in &ix.stab[c] {
        process((c * N_ECOSET + moved_edge(e, b, g, t)) as u32);
    }
}

fn read_thin(ix: &AeSym) -> HashMap<u32, usize> {
    let mut m = HashMap::new();
    for row in fs::read_to_string("thin48.txt").unwrap().lines() {
        let (i, cost) = row.split_once(' ').unwrap();
        let cost = cost.parse().unwrap();
        assert!((1..=48).contains(&cost));
        assert!(m.insert(i.parse().unwrap(), cost).is_none());
    }
    let mut short = HashMap::new();
    for row in fs::read_to_string("thin32.txt").unwrap().lines() {
        let (i, cost) = row.split_once(' ').unwrap();
        assert!(short
            .insert(i.parse::<u32>().unwrap(), cost.parse::<usize>().unwrap())
            .is_none());
    }
    assert_eq!(short.len(), 24623);
    assert_eq!(
        short,
        m.iter()
            .filter(|(_, c)| **c <= 32)
            .map(|(&k, &v)| (k, v))
            .collect()
    );
    for i in ELEVEN {
        assert!(m.insert(i, 0).is_none());
    }
    for (&i, &cost) in &m {
        images(ix, i, |j| assert_eq!(m.get(&j), Some(&cost)));
    }
    m
}

fn main() {
    let file = std::env::args().nth(1).expect("pass a plain slot list");
    let ix = AeSym::new(true);
    let mut orbits = read_joint();
    let oid = edge_ids(&ix, &orbits);
    let mut weights = vec![0u64; ix.cls.rep.len()];
    for &v in ix.cls.sym.iter() {
        weights[(v & 65535) as usize] += 1;
    }
    assert_eq!(syms().pairs.len(), 288);
    for (c, &w) in weights.iter().enumerate() {
        let rep = ix.cls.rep[c];
        let centres = mset().unrank(rep);
        assert_eq!(w * (1 + ix.stab[c].len() as u64), 288);
        for &(g, t) in &ix.stab[c] {
            assert_eq!(syms().apply_a(g as usize, t as usize, &centres), centres);
        }
    }
    if file == "--matrix" || file == "--family-matrix" || file == "--short-matrix" {
        verify_links(&ix, &orbits, &oid);
        let input = if file != "--matrix" {
            Some(std::env::args().nth(2).expect("pass family bits or packed short ranks"))
        } else {
            None
        };
        return matrix(&ix, &orbits, &oid, &weights, input, file == "--short-matrix");
    }
    let slots = {
        let data = fs::read("mask0.bin").unwrap();
        assert_eq!(data.len(), 5 * N);
        let mut ids: Vec<_> = data
            .chunks_exact(5)
            .map(|v| u32::from_le_bytes(v[..4].try_into().unwrap()))
            .collect();
        ids.sort_unstable();
        assert!(ids.windows(2).all(|w| w[0] < w[1]));
        ids
    };
    let index = |id: u32| {
        slots
            .binary_search(&id)
            .unwrap_or_else(|_| panic!("not a depth-ten slot: {id}"))
    };
    let mut passed = vec![false; N];
    let mut selected = 0;
    let mut direct = 0u64;
    let mut literal10 = 0;
    let mut literal11 = 0;
    let partners: Vec<_> = orbits
        .iter()
        .map(|o| {
            let a = o.links.iter().map(|&j| orbits[j].depth10).sum::<u64>();
            let b = o.links.iter().map(|&j| orbits[j].depth11).sum::<u64>();
            (a, b)
        })
        .collect();
    for line in BufReader::new(File::open(file).unwrap()).lines() {
        let id: u32 = line
            .unwrap()
            .trim()
            .parse()
            .expect("one unsigned slot number per line");
        let k = index(id);
        assert!(!passed[k], "duplicate slot {id}");
        passed[k] = true;
        selected += 1;
        let w = weights[id as usize / N_ECOSET];
        let (a, b) = partners[oid[id as usize % N_ECOSET]];
        direct += w;
        literal10 += 960 * w * a;
        literal11 += 960 * w * b;
    }
    // Use the actual stabilizers, not just divisibility of orbit sums.
    let mut closed = passed.clone();
    for (k, &id) in slots.iter().enumerate() {
        if passed[k] {
            images(&ix, id, |j| closed[index(j)] = true);
        }
    }
    let thin = read_thin(&ix);
    for &i in thin.keys() {
        if !ELEVEN.contains(&i) {
            index(i);
        }
    }
    let mut added = 0;
    let mut projections = 0;
    let mut totals = vec![0u64; orbits.len()];
    for (k, &id) in slots.iter().enumerate() {
        let w = weights[id as usize / N_ECOSET];
        let i = oid[id as usize % N_ECOSET];
        totals[i] += w;
        if closed[k] {
            images(&ix, id, |j| assert!(closed[index(j)]));
            added += usize::from(!passed[k]);
            projections += w;
            orbits[i].hist[2 * thin.get(&id).copied().unwrap_or(OTHER) + 1] += w;
        }
    }
    for (&id, &cost) in &thin {
        if cost == 0 || !closed[index(id)] {
            orbits[oid[id as usize % N_ECOSET]].hist[2 * cost] += weights[id as usize / N_ECOSET];
        }
    }
    assert_eq!(totals.iter().sum::<u64>(), 6_617_546_556);
    for (i, o) in orbits.iter_mut().enumerate() {
        assert_eq!(totals[i], o.size * o.depth10);
        for n in &mut o.hist {
            assert_eq!(*n % o.size, 0);
            *n /= o.size;
        }
        assert_eq!(o.hist[0], o.depth11);
        let counted = o.hist[2..].iter().sum::<u64>();
        assert!(counted <= o.depth10);
        o.hist[2 * OTHER] = o.depth10 - counted;
    }
    if std::env::args().nth(2).as_deref() == Some("--partners") {
        audit_partners(&ix, &orbits, &oid, &slots, &closed, &thin);
    }
    let mut matrix = [[0u64; DIM]; DIM];
    for o in &orbits {
        let mut opposite = [0; DIM];
        for &j in &o.links {
            for (x, &y) in opposite.iter_mut().zip(&orbits[j].hist) {
                *x += y;
            }
        }
        for (i, &x) in o.hist.iter().enumerate() {
            if x == 0 {
                continue;
            }
            for (j, &y) in opposite.iter().enumerate() {
                matrix[i][j] += 960 * o.size * x * y;
            }
        }
    }
    let mass = |f: fn(usize, usize, bool, bool) -> bool| {
        let mut sum = 0u64;
        for i in 0..DIM {
            for j in 0..DIM {
                assert_eq!(matrix[i][j], matrix[j][i]);
                if f(i / 2, j / 2, i % 2 == 1, j % 2 == 1) {
                    sum += matrix[i][j];
                }
            }
        }
        sum
    };
    let all = mass(|_, _, _, _| true);
    let direct11 = mass(|i, j, _, _| i == 0 && j == 0);
    let mixed = mass(|i, j, _, _| (i == 0) ^ (j == 0));
    let one = mass(|_, _, u, _| u);
    let one10 = mass(|_, j, u, _| j > 0 && u);
    let both = mass(|_, _, u, v| u && v);
    let either = mass(|_, _, u, v| u || v);
    let min15 = mass(|i, j, _, _| i.min(j) <= 15);
    let fold = mass(|i, j, _, _| i + j <= 48);
    let prior = mass(|i, j, _, _| i.min(j) <= 15 || i + j <= 48);
    let fresh = mass(|i, j, u, v| i.min(j) > 15 && i + j > 48 && (u || v));
    let union = mass(|i, j, u, v| i.min(j) <= 15 || i + j <= 48 || u || v);
    assert_eq!(all, 1_155_720_372_584_474_880);
    assert_eq!((direct11, mixed), (138240, 41153495040));
    assert_eq!(min15, 3590783377920);
    assert_eq!(fold, 30019991040);
    assert_eq!(either, 2 * one - both);
    assert_eq!(union, prior + fresh);
    assert!(one10 >= literal10 && one - one10 >= literal11);
    if added == 0 {
        assert_eq!(one10, literal10);
        assert_eq!(one - one10, literal11);
    }
    println!("input slots {selected} projections {direct} one side 10x10 {literal10} one side 10x11 {literal11}");
    println!(
        "stabilizer closure extra {added} slots {} projections {projections}",
        selected + added
    );
    println!("closed one side 10x10 {one10} one side 10x11 {} both {both} either 10x10 {} either all {either}",one-one10,2*one10-both);
    println!("prior 11x11 {direct11} mixed {mixed} through minimum 15 {min15} fold48 {fold} fold48 extra {} union {prior}",prior-min15);
    println!(
        "uniform overlap {} added {fresh} combined {union} remaining {} difficult {all}",
        either - fresh,
        all - union
    );
}

fn verify_links(ix: &AeSym, orbits: &[Orbit], oid: &[usize]) {
    use omelettehedron::{
        coord::{edge_chirality, triple_pieces},
        cube::{Cube, SWAP_AB},
    };
    let n = orbits.len();
    let mut reps = vec![0; n];
    for (e, &i) in oid.iter().enumerate() {
        reps[i] = e;
    }
    let pieces = triple_pieces();
    for (i, o) in orbits.iter().enumerate() {
        let (_, e, b) = ix.decode(reps[i]);
        let labels = mset().unrank(e);
        let mut actual = [0; 81];
        for (z, j) in actual.iter_mut().enumerate() {
            let mut used = [0; 4];
            let ep = labels.map(|h| {
                let k = h as usize;
                let start = z / 3usize.pow(k as u32) % 3;
                let pos = (start + used[k] * (1 + usize::from((b >> k) & 1))) % 3;
                used[k] += 1;
                pieces[k][pos]
            });
            assert_eq!(edge_chirality(&ep), b);
            let swap = Cube {
                ep,
                ..Cube::solved()
            }
            .conjugate(&SWAP_AB)
            .unwrap();
            *j = oid[mset().rank(&swap.etri()) as usize * 8
                + usize::from(edge_chirality(&swap.ep) & 7)];
        }
        let mut expected = o.links;
        actual.sort_unstable();
        expected.sort_unstable();
        assert_eq!(actual, expected);
        assert!(o.links.iter().all(|&j| orbits[j].links.contains(&i)));
    }
    println!("verified {} directed lifts", 81 * n);
}

// Conditional scheduling diagnostic only. Reconstruct the lift multiset from
// the last edge in each orbit (joint.rs uses the first), then check the
// proposed omissions against all directed links, including repeated lifts.
fn audit_partners(
    ix: &AeSym,
    orbits: &[Orbit],
    oid: &[usize],
    slots: &[u32],
    closed: &[bool],
    thin: &HashMap<u32, usize>,
) {
    verify_links(ix, orbits, oid);
    let n = orbits.len();
    // Each slot's viable lifts depend only on its cost and edge orbit.
    let mut counts = vec![[0u64; OTHER + 1]; n];
    for (&id, &done) in slots.iter().zip(closed) {
        if !done {
            counts[oid[id as usize % N_ECOSET]][thin.get(&id).copied().unwrap_or(OTHER)] += 1;
        }
    }
    for prior in [false, true] {
        let mut hist = [0u64; 82];
        let mut weight = vec![0u64; n];
        for (i, o) in orbits.iter().enumerate() {
            for (a, &count) in counts[i].iter().enumerate() {
                if count == 0 {
                    continue;
                }
                let live = o
                    .links
                    .iter()
                    .filter(|&&j| {
                        (0..=OTHER).any(|b| {
                            orbits[j].hist[2 * b] > 0 && (!prior || (a.min(b) > 15 && a + b > 48))
                        })
                    })
                    .count();
                hist[live] += count;
                if live > 0 {
                    weight[i] += count;
                }
            }
        }
        let total: u64 = hist.iter().sum();
        let lifts: u64 = hist.iter().enumerate().map(|(k, &c)| k as u64 * c).sum();
        println!("prior={prior} slots {total} none {} all {} live lifts {lifts} of {} histogram {hist:?}",hist[0],hist[81],81*total);
        // Greedy by remaining slot count per distinct available neighbour
        // (including self in the denominator). Keep the depth-11 exclusion
        // even when earlier coverage is assumed.
        let mut free: Vec<_> = orbits
            .iter()
            .enumerate()
            .map(|(i, o)| {
                weight[i] > 0 && o.links.iter().all(|&j| i != j && orbits[j].depth11 == 0)
            })
            .collect();
        let adj: Vec<_> = orbits
            .iter()
            .map(|o| {
                let mut row = o.links.to_vec();
                row.sort_unstable();
                row.dedup();
                row
            })
            .collect();
        let mut picked = vec![false; n];
        loop {
            let best = (0..n).filter(|&i| free[i]).max_by_key(|&i| {
                let degree = adj[i].iter().filter(|&&j| free[j]).count();
                (weight[i] * 1000000 / (degree as u64 + 1), weight[i], i)
            });
            let Some(i) = best else { break };
            picked[i] = true;
            free[i] = false;
            for &j in &adj[i] {
                free[j] = false;
            }
        }
        let mut saved = 0;
        for (i, o) in orbits.iter().enumerate() {
            if picked[i] {
                saved += weight[i];
                for &j in &o.links {
                    assert!(!picked[j] && orbits[j].depth11 == 0);
                }
            }
        }
        println!(
            "prior={prior} greedy orbits {} additional slots {saved} left {}",
            picked.iter().filter(|&&v| v).count(),
            total - hist[0] - saved
        );
    }
}

// Classify the entire regular puzzle by the two entrance ranks. The
// stored ranks suffice, regardless of whether a shorter entrance exists.
fn matrix(ix: &AeSym, orbits: &[Orbit], oid: &[usize], weights: &[u64], bits: Option<String>, short: bool) {
    const D: usize = 12;
    const S: usize = 15;
    let mut f = BufReader::new(File::open("ranks.bin").unwrap());
    let mut extra = bits.map(|path| BufReader::new(File::open(path).unwrap()));
    let mut marks = vec![0u8; N_ECOSET / 8];
    let mut sec = vec![0u8; N_ECOSET / 2];
    let mut joint = vec![[[0u64; S]; D]; if short { orbits.len() } else { 0 }];
    // Optional path multiplicities in increasing slot order, short rank ten only.
    let paths = if short { std::env::args().nth(3).map(|p| fs::read(p).unwrap()) } else { None };
    let mut at = 0usize;
    let mut ways = vec![0u8; N_ECOSET];
    let mut multiplicity = vec![[[0u64; 256]; 2]; if paths.is_some() { orbits.len() } else { 0 }];
    let mut long = vec![[0u64; 4]; orbits.len()];
    let mut raw = vec![0u8; N_ECOSET / 2];
    let mut count = vec![[0u64; D]; orbits.len()];
    let mut slots = [0u64; D];
    let mut stabilizers = 0u64;
    for (c, &w) in weights.iter().enumerate() {
        f.read_exact(&mut raw).unwrap();
        if let Some(reader) = extra.as_mut() {
            reader.read_exact(if short { &mut sec } else { &mut marks }).unwrap();
        }
        let rank = |e: usize| (raw[e / 2] >> (4 * (e & 1)) & 15) as usize;
        let srank = |e: usize| (sec[e / 2] >> (4 * (e & 1)) & 15) as usize;
        let long_only = |e: usize| if short {
            (7..=9).contains(&rank(e)) && srank(e) > rank(e)
        } else {
            (marks[e / 8] >> (e & 7)) & 1 != 0
        };
        for (e, &i) in oid.iter().enumerate() {
            let d = rank(e);
            slots[d] += 1;
            count[i][d] += w;
            if short {
                let s = srank(e);
                assert!(s >= d && s < S);
                joint[i][d][s] += w;
                if s == 10 {
                    if let Some(p) = paths.as_ref() {
                        let k = p[at] as usize;
                        at += 1;
                        assert_ne!(k, 0);
                        ways[e] = k as u8;
                        multiplicity[i][usize::from(d >= 9)][k] += w;
                    }
                }
            }
            if long_only(e) {
                assert!((7..=9).contains(&d));
                long[i][d - 7] += w;
            }
        }
        // Equal ranks on all edges related by the centre stabilizer are
        // necessary to divide per-orbit counts by the edge orbit size.
        for &(g, t) in &ix.stab[c] {
            for e in 0..N_ECOSET {
                let (_, x, b) = ix.decode(e);
                let y = moved_edge(x, b, g, t);
                assert_eq!(oid[e], oid[y]);
                assert_eq!(rank(e), rank(y), "centre {c} edge {e} -> {y}");
                if short {
                    assert_eq!(srank(e), srank(y), "short centre {c} edge {e} -> {y}");
                    if paths.is_some() && srank(e) == 10 {
                        assert_eq!(ways[e], ways[y], "path count centre {c} edge {e} -> {y}");
                    }
                }
                assert_eq!(long_only(e), long_only(y), "centre {c} edge {e} -> {y}");
            }
            stabilizers += N_ECOSET as u64;
        }
    }
    assert_eq!(f.read(&mut [0]).unwrap(), 0);
    if let Some(reader) = extra.as_mut() {
        assert_eq!(reader.read(&mut [0]).unwrap(), 0);
    }
    for (o, counts) in orbits.iter().zip(&mut count) {
        for n in counts.iter_mut() {
            assert_eq!(*n % o.size, 0);
            *n /= o.size;
        }
        assert_eq!(counts[10], o.depth10);
        assert_eq!(counts[11], o.depth11);
        assert_eq!(counts.iter().sum::<u64>(), 369600);
    }
    let mut pairs = [[0u128; D]; D];
    for (i, o) in orbits.iter().enumerate() {
        for &j in &o.links {
            for (a, &x) in count[i].iter().enumerate() {
                if x == 0 {
                    continue;
                }
                for (b, &y) in count[j].iter().enumerate() {
                    pairs[a][b] += u128::from(x) * u128::from(y) * u128::from(o.size) * 960;
                }
            }
        }
    }
    let total = pairs.iter().flatten().sum::<u128>();
    assert_eq!(total, 31_408_133_379_194_880_000_000);
    println!(
        "slots {:?} stabilizer checks {stabilizers} total {total}",
        slots
    );
    for a in 0..D {
        for b in 0..D {
            assert_eq!(pairs[a][b], pairs[b][a]);
        }
        println!("rank {a} {:?}", pairs[a]);
    }
    for d in [9, 10, 11] {
        let both = pairs[d..].iter().flat_map(|v| &v[d..]).sum::<u128>();
        if d == 10 {
            assert_eq!(both, 1_155_720_372_584_474_880);
        }
        let one = pairs[d..].iter().flatten().sum::<u128>();
        println!(
            "minimum {d} one {one} both {both} saved by choice {}",
            one - both
        );
    }
    if extra.is_some() {
        for (k, o) in orbits.iter().enumerate() {
            for n in &mut long[k][..3] {
                assert_eq!(*n % o.size, 0);
                *n /= o.size;
            }
            long[k][3] = o.long10;
            for d in 7..=10 {
                assert!(long[k][d - 7] <= count[k][d]);
            }
        }
        let expected = [34760384016u64, 201089779452, 56215569576, 4836];
        // Each lift fixes a shared physical edge permutation. The opposite
        // centre choices are then two independent coordinates, and the
        // 960 corner choices are free. No independence of finish success
        // is needed. These counts concern the projection test only.
        let join = |v: &[u64]| -> u128 {
            orbits.iter().enumerate().map(|(i, o)| {
                let other: u64 = o.links.iter().map(|&j| v[j]).sum();
                u128::from(o.size) * u128::from(v[i]) * u128::from(other) * 960
            }).sum()
        };
        for d in 7..=10 {
            let only: Vec<_> = long.iter().map(|x| x[d - 7]).collect();
            let mass: u64 = orbits.iter().zip(&only).map(|(o, x)| o.size * x).sum();
            assert_eq!(mass, expected[d - 7]);
            let layer: Vec<_> = count.iter().map(|x| x[d]).collect();
            assert_eq!(join(&layer), pairs[d][d]);
            println!("rank {d} long_only {mass} tied {} tied_both_long {}", pairs[d][d], join(&only));
        }
        for r in 7..=9 {
            let mut unresolved: Vec<u64> = count.iter().map(|x| x[r..].iter().sum()).collect();
            let base = pairs[r..].iter().flat_map(|v| &v[r..]).sum::<u128>();
            assert_eq!(join(&unresolved), base);
            let mut previous = base;
            for d in r..=10 {
                for (i, n) in unresolved.iter_mut().enumerate() {
                    *n -= count[i][d] - long[i][d - 7];
                }
                let left = join(&unresolved);
                assert!(left <= previous);
                println!("budget {} short_through {d} original {base} remaining {left}", r + 22);
                previous = left;
            }
        }
        if short {
            let mut weighted = [[0u64; S]; D];
            for (i, o) in orbits.iter().enumerate() {
                for (d, row) in joint[i].iter_mut().enumerate() {
                    for (s, x) in row.iter_mut().enumerate() {
                        weighted[d][s] += *x;
                        assert_eq!(*x % o.size, 0);
                        *x /= o.size;
                    }
                    assert_eq!(row.iter().sum::<u64>(), count[i][d]);
                    if (7..=10).contains(&d) {
                        assert_eq!(row[d+1..].iter().sum::<u64>(), long[i][d-7]);
                    }
                }
            }
            for (d, row) in weighted.iter().enumerate() {
                println!("ordinary {d} short {row:?}");
            }
            let marginal: [u64; S] = std::array::from_fn(|s| weighted.iter().map(|v| v[s]).sum());
            assert_eq!(marginal[0], 2592);
            println!("short marginal {marginal:?}");
            // Classes in priority order for the clipped corner counts.
            // The blocker on the opposite side is a condition on centres
            // and edges, independent of the chosen spatial corners.
            let bins: Vec<[u64; 5]> = joint.iter().map(|a| {
                [
                    a[..9].iter().flatten().sum(),
                    a[9][9],
                    a[9][10..].iter().sum(),
                    a[10][10],
                    a[10][11..].iter().sum::<u64>() + a[11].iter().sum::<u64>(),
                ]
            }).collect();
            let mut cross = [[0u128; 5]; 5];
            for (i, o) in orbits.iter().enumerate() {
                assert_eq!(bins[i].iter().sum::<u64>(), 369600);
                for &j in &o.links {
                    for (r, &x) in bins[i].iter().enumerate() {
                        for (s, &y) in bins[j].iter().enumerate() {
                            cross[r][s] += u128::from(o.size * x * y) * 960;
                        }
                    }
                }
            }
            for (r, row) in cross.iter().enumerate() {
                for (s, v) in row.iter().enumerate() {
                    assert_eq!(*v, cross[s][r]);
                }
                let n = orbits.iter().zip(&bins).map(|(o, b)| o.size * b[r]).sum::<u64>();
                assert_eq!(row.iter().sum::<u128>(), u128::from(n) * 81 * 369600 * 960);
                println!("priority {r} projections {n} ordered {row:?}");
            }
            assert_eq!(cross.iter().flatten().sum::<u128>(), total);
            assert_eq!(cross[4][4], 28800000);
            // Keep the fine ordinary/short split on both sides. Ranks
            // below seven already have a 29-turn route on their own.
            let mut cells = vec![(0, 0)];
            for d in 7..D {
                for s in d..S {
                    if weighted[d][s] != 0 {
                        cells.push((d, s));
                    }
                }
            }
            let fine: Vec<Vec<u64>> = joint.iter().map(|a| {
                cells.iter().map(|&(d, s)| {
                    if d == 0 { a[..7].iter().flatten().sum() } else { a[d][s] }
                }).collect()
            }).collect();
            let mut exact = vec![vec![0u128; cells.len()]; cells.len()];
            for (i, o) in orbits.iter().enumerate() {
                assert_eq!(fine[i].iter().sum::<u64>(), 369600);
                for &j in &o.links {
                    for (r, &x) in fine[i].iter().enumerate() {
                        if x != 0 {
                            for (p, &y) in fine[j].iter().enumerate() {
                                exact[r][p] += u128::from(o.size * x * y) * 960;
                            }
                        }
                    }
                }
            }
            for (i, row) in exact.iter().enumerate() {
                let (d, s) = cells[i];
                for (j, x) in row.iter().enumerate() {
                    assert_eq!(*x, exact[j][i]);
                }
                let n = if d == 0 { weighted[..7].iter().flatten().sum() } else { weighted[d][s] };
                assert_eq!(row.iter().sum::<u128>(), u128::from(n) * 81 * 369600 * 960);
                println!("fine {d} {s} projections {n} ordered {row:?}");
            }
            assert_eq!(exact.iter().flatten().sum::<u128>(), total);
            if let Some(p) = paths.as_ref() {
                assert_eq!(at, p.len());
                assert_eq!(at, 279353274);
                for (i, buckets) in multiplicity.iter_mut().enumerate() {
                    for (j, v) in buckets.iter_mut().enumerate() {
                        for x in v.iter_mut() {
                            assert_eq!(*x % orbits[i].size, 0);
                            *x /= orbits[i].size;
                        }
                        let rr = if j == 0 { 0..9 } else { 9..D };
                        assert_eq!(v.iter().sum::<u64>(), rr.map(|d| joint[i][d][10]).sum::<u64>());
                    }
                }
                // A side at short rank eleven has no ten-turn entrance.
                for r in [0, 9] {
                    let mut v: Vec<u64> = joint.iter().map(|a| {
                        a[r..].iter().flat_map(|row| &row[11..]).sum()
                    }).collect();
                    for k in 0..=255 {
                        for (i, x) in v.iter_mut().enumerate() {
                            *x += multiplicity[i][1][k];
                            if r == 0 { *x += multiplicity[i][0][k]; }
                        }
                        if k <= 8 || k.is_power_of_two() || k >= 254 {
                            let mass: u64 = orbits.iter().zip(&v).map(|(o, x)| o.size * x).sum();
                            let both = join(&v);
                            println!("ordinary >= {r} short >= 10 capped_paths <= {k} projections {mass} both {both}");
                            if k == 0 {
                                assert_eq!(both, if r == 0 {57565440} else {46920960});
                            } else if k == 255 {
                                assert_eq!(both, if r == 0 {144843245622456238080} else {104574512581595550720});
                            }
                        }
                    }
                }
            }
            // Both sides must fail BOTH tests to survive. Holding the shared
            // edge fixed is essential. The two ranks on one side are dependent.
            for r in [0, 7, 8, 9, 10, 11] {
                let mut previous = pairs[r..].iter().flat_map(|v| &v[r..]).sum::<u128>();
                for s in 7..S {
                    let v: Vec<u64> = joint.iter().map(|a| {
                        a[r..].iter().flat_map(|row| &row[s+1..]).sum()
                    }).collect();
                    let mass: u64 = orbits.iter().zip(&v).map(|(o, x)| o.size * x).sum();
                    let both = join(&v);
                    assert!(both <= previous);
                    if s < r {
                        assert_eq!(both, previous);
                    }
                    println!("ordinary >= {r} short > {s} projections {mass} both {both}");
                    previous = both;
                    if mass == 0 { break; }
                }
            }
        }
    }
}
