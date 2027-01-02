//! From upper/ after route_inputs.py and a release build of uniform:
//! python3 -B audit_lift.py
//! rustc --edition=2021 -O -C lto=fat -C panic=abort -C codegen-units=1 -L dependency=target/release/deps --extern omelettehedron=$(ls target/release/deps/libomelettehedron-*.rlib | head -1) audit_lift.rs -o ../data/upper/audit-lift
//! (cd ../data/upper && RAYON_NUM_THREADS=1 ./audit-lift)
//!
//! Check the interface to Refiner::route, factoring out arbitrary B sites and
//! corners. Neither route coverage nor completeness of the key DB is tested.
use omelettehedron::{
    chen::space::space,
    coord::{corners, mset, triple_pieces},
    cube::Cube,
    geometry::A_FACES,
};
use std::{
    collections::{HashMap, HashSet},
    fs,
};
type P = [u8; 12];
type T = [u8; 24];
const Q: usize = 37260;
const M: usize = 369600;
const PAT: usize = 3 + 24 * 16 + 27 * 82 + 12 * 81;
fn take<const N: usize>(b: &mut &[u8]) -> [u8; N] {
    let (x, y) = b.split_at(N);
    *b = y;
    x.try_into().unwrap()
}
fn gather<const N: usize>(x: [u8; N], p: [u8; N]) -> [u8; N] {
    p.map(|i| x[i as usize])
}
fn inv(p: P) -> P {
    let mut a = [255; 12];
    for (i, v) in p.into_iter().enumerate() {
        a[v as usize] = i as u8;
    }
    assert!(!a.contains(&255));
    a
}
fn pattern(xa: P, ep: P) -> T {
    std::array::from_fn(|i| if i < 12 { ep[i] } else { xa[i - 12] })
}
fn main() {
    let actions = fs::read("lift-actions.bin").unwrap();
    let mut b = actions.as_slice();
    let order: T = take(&mut b);
    let edge: P = take(&mut b);
    let acol: [u8; 4] = take(&mut b);
    let frames: Vec<(T, P)> = (0..12).map(|_| (take(&mut b), take(&mut b))).collect();
    let turns: [T; 4] = std::array::from_fn(|_| take(&mut b));
    let syms: Vec<(T, P, [u8; 4], P, [u8; 4])> = (0..24)
        .map(|_| {
            (
                take(&mut b),
                take(&mut b),
                take(&mut b),
                take(&mut b),
                take(&mut b),
            )
        })
        .collect();
    let columns = take::<{ 960 * 12 }>(&mut b);
    assert!(b.is_empty());
    let raw = fs::read("anchors.bin").unwrap();
    let at = |i: usize| u32::from_le_bytes(raw[4 * i..4 * i + 4].try_into().unwrap()) as usize;
    assert_eq!(at(0), 0x414e4331);
    let sym = raw.len() / 4 - 24 * M;
    let rank = sym - (1 << 24);
    let route = fs::read("route-map.bin").unwrap();
    let mut input = &route[28 + 1396 * 12..];
    let moves: Vec<(T, P, P)> = (0..16)
        .map(|_| (take(&mut input), take(&mut input), take(&mut input)))
        .collect();
    let s = space();
    let z = Cube::solved();
    let id: P = std::array::from_fn(|i| i as u8);
    // Match the actual numbering of symmetry rows by the complete B action.
    let mut native = vec![];
    for (k, (f, g)) in s.pat.sym_xb.iter().enumerate() {
        let hits: Vec<_> = syms
            .iter()
            .filter(|(_, _, _, p, c)| p == &g[..12] && c == &f[..4])
            .collect();
        assert_eq!(hits.len(), 1);
        let &(_, _, _, p, c) = hits[0];
        native.push(*hits[0]);
        for i in 0..M {
            let x = gather(mset().unrank(i as u32), p).map(|v| c[v as usize]);
            let code = x.iter().rev().fold(0, |a, &v| 4 * a + v as usize);
            assert_eq!(at(sym + k * M + i), at(rank + code));
        }
    }
    assert_eq!(native.iter().collect::<HashSet<_>>().len(), 24);
    // Native and solver AE gathers must coincide on all 24 basis labels.
    for (m, &(sites, _, _)) in moves.iter().enumerate() {
        let y = Cube {
            ep: id,
            xa: id,
            ..z
        }
        .apply(m);
        let step = pattern(y.xa.map(|i| i + 12), y.ep);
        assert_eq!(gather(order, step), gather(sites, order));
    }
    // Recover the uniform inverse-corner table via its A walks.
    let mut bp = vec![[255; 12]; 11520];
    bp[0] = id;
    let mut queue = vec![0];
    for j in 0..11520 {
        let i = queue[j];
        for f in A_FACES {
            let m = s
                .pat
                .pmove
                .iter()
                .position(|&v| v as usize == 2 * f)
                .unwrap();
            let n = s.corners.next[i][m] as usize;
            let y = gather(bp[i], s.pat.xb_src[m]);
            if bp[n][0] == 255 {
                bp[n] = y;
                queue.push(n);
            }
            assert_eq!(bp[n], y);
        }
    }
    assert_eq!(queue.len(), 11520);
    if std::env::args().nth(1).as_deref() == Some("--check-centres") {
        let map = fs::read(std::env::args().nth(2).unwrap()).unwrap();
        assert_eq!(map.as_slice(), bp.as_flattened());
        println!("matched all {} physical centre pullbacks", bp.len());
    }
    // Independently recover fixed corner gathers from the native route turns.
    let mut cols = vec![[255; 12]; 960];
    let first = corners().id(&z) as usize;
    cols[first] = id;
    let mut queue = vec![first];
    for j in 0..960 {
        let i = queue[j];
        let (cp, co) = corners().id_to_state[i];
        let x = Cube {
            cp,
            co,
            xb: id,
            ..z
        };
        for (m, &(_, pc, xb)) in moves.iter().enumerate() {
            let y = x.apply(m);
            assert_eq!(y.xb, xb);
            let n = corners().id(&y) as usize;
            let h = gather(cols[i], pc);
            if cols[n][0] == 255 {
                cols[n] = h;
                queue.push(n);
            }
            assert_eq!(cols[n], h);
        }
    }
    assert_eq!(queue.len(), 960);
    for (i, &c) in cols.iter().enumerate() {
        assert_eq!(inv(c), columns[i * 12..i * 12 + 12]);
        assert_eq!(bp[s.corners.of_fixed[i] as usize], c);
    }
    // For arbitrary incoming B gather G and corner C the two frame
    // permutations cancel: G F (C F)^-1 = G C^-1.
    let mut frame = vec![];
    for r in 0..12 {
        let f: P = s.rot_xb[r][..12].try_into().unwrap();
        let matches: Vec<_> = frames.iter().filter(|x| x.1 == f).collect();
        assert_eq!(matches.len(), 1);
        frame.push(matches[0].0);
        for (i, &c) in cols.iter().enumerate() {
            let pc = s.corners.of_fixed[960 * r + i] as usize;
            assert_eq!(gather(f, inv(bp[pc])), inv(c));
        }
    }
    assert_eq!(frame.iter().collect::<HashSet<_>>().len(), 12);
    println!(
        "checked 12 frames x 960 corners and {} symmetry ranks",
        24 * M
    );
    let reps: Vec<_> = s
        .pat
        .cfg
        .iter()
        .map(|&i| {
            let (xa, ep) = s.cfgs[i as usize];
            pattern(xa, ep)
        })
        .collect();
    assert_eq!(reps.len(), Q);
    // Extract the 27 root names from identity entries, then reconstruct
    // every possible normalizing (symmetry, trit) pair on native sites.
    let unit = native.iter().position(|a| a.3 == id).unwrap();
    let mut roots = HashMap::new();
    for (q, &x) in reps.iter().enumerate() {
        let p = PAT + 58 * q;
        let n = at(p) & 255;
        assert!((1..=24).contains(&n) && at(p) >> 8 < 27);
        if (1..=n).any(|j| at(p + j) == unit << 8) {
            assert!(roots.insert(at(p) >> 8, x).is_none());
        }
    }
    assert_eq!(roots.len(), 27);
    let mut targets = HashMap::new();
    for (shape, x) in roots {
        for e in 0..81 {
            let mut y = x;
            let mut a = e;
            for p in turns {
                for _ in 0..a % 3 {
                    y = gather(y, p);
                }
                a /= 3;
            }
            assert!(targets.insert(y, (shape, e)).is_none());
        }
    }
    let mut ways = 0;
    let mut label = [usize::MAX; Q];
    let mut multiplicity = [[0usize; 81]; 27];
    for (q, &x) in reps.iter().enumerate() {
        let p = PAT + 58 * q;
        let mut expected = vec![];
        for (k, &(g, ec, ac, _, _)) in native.iter().enumerate() {
            let mut y = gather(x, g);
            for i in 0..24 {
                y[i] = if i < 12 {
                    ec[y[i] as usize]
                } else {
                    ac[y[i] as usize]
                };
            }
            if let Some(&(shape, e)) = targets.get(&y) {
                assert_eq!(at(p) >> 8, shape);
                expected.push(k << 8 | e);
            }
        }
        let mut found: Vec<_> = (1..=(at(p) & 255)).map(|j| at(p + j)).collect();
        found.sort_unstable();
        assert_eq!(found, expected, "q={q}");
        // A single pattern can admit several normalizers. They must
        // all name the same projected target. Count all normalizers
        // rather than choosing an arbitrary first representative.
        let shape = at(p) >> 8;
        let table = 3 + 24 * 16 + 82 * shape;
        label[q] = at(table + 1 + (found[0] & 255));
        assert!(label[q] < 27);
        for &way in &found {
            assert_eq!(label[q], at(table + 1 + (way & 255)));
            multiplicity[shape][way & 255] += 1;
        }
        assert_eq!(found.len() * at(table), 24);
        ways += found.len();
    }
    println!("checked {ways} normalizers on {Q} representatives");
    let triples = triple_pieces();
    for i in 0..12 {
        assert_eq!(edge[triples[i / 3][i % 3] as usize], route[16 + i]);
    }
    let mut seen = HashSet::new();
    let mut counts = vec![0; Q];
    let mut short = 0;
    let mut distribution = [0u32; 82];
    let mut short_histogram = None;
    let mut long_histogram = None;
    let mut first = Vec::new();
    let mut eight = Vec::new();
    let export_all = std::env::args().nth(1).as_deref() == Some("--all-labels");
    let mut tagged = Vec::new();
    let mut prev = None;
    while !input.is_empty() {
        let t: T = take(&mut input);
        let [flag] = take(&mut input);
        assert!(prev.is_none_or(|v| v < t));
        prev = Some(t);
        let x = gather(t, order);
        let ep: P = std::array::from_fn(|i| edge.iter().position(|&v| v == x[i]).unwrap() as u8);
        let xa: P =
            std::array::from_fn(|i| acol.iter().position(|&v| v == x[i + 12]).unwrap() as u8);
        let y = Cube { ep, xa, ..z };
        let cfg = s.id(&y).unwrap();
        assert_eq!(s.cfgs[cfg as usize], (xa, ep));
        let q = s.pat.of_cfg[cfg as usize] as usize;
        let r = s.rot[cfg as usize] as usize;
        let mut pad = [0; 16];
        pad[..12].copy_from_slice(&id);
        assert_eq!(s.pattern_xb(cfg, &pad)[..12], s.rot_xb[r][..12]);
        assert_eq!(gather(pattern(xa, ep), frame[r]), reps[q]);
        let shape = at(PAT + 58 * q) >> 8;
        if export_all {
            tagged.extend_from_slice(&t);
            tagged.push(label[q] as u8);
        }
        if shape == 1 {
            first.extend_from_slice(&t);
        }
        if label[q] == 8 {
            eight.extend_from_slice(&t);
        }
        assert_eq!(flag, u8::from(matches!(shape, 1..=8 | 10 | 11 | 19)));
        short += flag as usize;
        counts[q] += 1;
        if seen.contains(&cfg) {
            continue;
        }
        // Each cyclic action on values commutes with all site permutations.
        // Partition into free 81-element fibres. Any base in a fibre gives
        // the same list up to one common translation of the four trits.
        let mut frequency = [0u32; 27];
        for e in 0..81 {
            let mut relabel = id;
            let mut a = e;
            for row in triples {
                for j in 0..3 {
                    relabel[row[j] as usize] = row[(j + a % 3) % 3];
                }
                a /= 3;
            }
            let other = s
                .id(&Cube {
                    ep: gather(relabel, ep),
                    ..y
                })
                .unwrap();
            assert!(seen.insert(other));
            let rep = s.pat.of_cfg[other as usize] as usize;
            assert_eq!(label[q], label[rep]);
            frequency[at(PAT + 58 * rep) >> 8] += 1;
        }
        distribution[frequency[1] as usize] += 1;
        if flag == 1 {
            assert_eq!(frequency[1], 3);
            assert_eq!(*short_histogram.get_or_insert(frequency), frequency);
        } else {
            assert_eq!(frequency[1], 0);
            if label[q] != 0 {
                assert_eq!(*long_histogram.get_or_insert(frequency), frequency);
            } else {
                assert_eq!(frequency[0], 81);
            }
        }
    }
    assert_eq!(seen.len(), 447120);
    assert_eq!(s.cfgs.len(), seen.len());
    assert_eq!(short, 209952);
    assert_eq!(first.len(), 8 * 12 * 81 * 24);
    assert_eq!(eight.len(), 96 * 81 * 24);
    if export_all {
        use std::io::Write;
        assert_eq!(tagged.len(), 447120 * 25);
        for counts in &multiplicity {
            assert_eq!(*counts, [24; 81]);
        }
        fs::File::create_new(std::env::args().nth(2).unwrap())
            .unwrap()
            .write_all(&tagged)
            .unwrap();
    }
    if std::env::args().nth(1).as_deref() == Some("--label-eight") {
        use std::io::Write;
        for counts in &multiplicity {
            assert_eq!(*counts, [24; 81]);
        }
        fs::File::create_new(std::env::args().nth(2).unwrap())
            .unwrap()
            .write_all(&eight)
            .unwrap();
        println!("label 8 native patterns {}", eight.len() / 24);
    }
    if std::env::args().nth(1).as_deref() == Some("--shape-one") {
        use std::io::Write;
        fs::File::create_new(std::env::args().nth(2).unwrap())
            .unwrap()
            .write_all(&first)
            .unwrap();
        println!("shape 1 native patterns {}", first.len() / 24);
    }
    assert!(counts.iter().all(|&n| n == 12));
    assert_eq!((distribution[0], distribution[3]), (2928, 2592));
    if std::env::args().nth(1).as_deref() == Some("--shape-counts") {
        println!("shape 1 in 81 lifts: 2928 fibres with none, 2592 with three");
        println!("every short fibre, by solver shape: {:?}", short_histogram.unwrap());
        println!("every nonzero long fibre, by solver shape: {:?}", long_histogram.unwrap());
    }
    println!(
        "checked {} physical patterns, {} short, {} lift fibres",
        seen.len(),
        short,
        seen.len() / 81
    );
}
