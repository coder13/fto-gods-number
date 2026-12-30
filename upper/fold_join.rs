// fold join K DIRECT [TABLE_LIMIT] > folded.txt
// Input: thin{TABLE_LIMIT}.txt and routes{TABLE_LIMIT}.log, default TABLE_LIMIT=K.
// Like exceptions --through K --bases followed by fold bases, without
// materializing all physical bases or all transformed AE projections.
use super::{base, parse, Motion};
use omelettehedron::{
    coord::{mset, triple_pieces, Coords},
    cube::{Cube, SWAP_AB},
    sym::{edge_syms, syms},
    tables::{AeIndex, AeSym},
};
use std::{
    collections::{BTreeSet, HashMap, HashSet},
    fs,
    io::{BufWriter, Write},
};

pub(super) fn run(args: &[String], ops: &[Motion]) {
    assert!((4..=5).contains(&args.len()));
    let k: usize = args[2].parse().unwrap();
    let table = args.get(4).map_or(k, |s| s.parse().unwrap());
    assert!(k <= table && (32..=64).contains(&table));
    let direct: BTreeSet<_> = fs::read_to_string(&args[3])
        .unwrap()
        .lines()
        .map(parse)
        .collect();
    assert_eq!(direct.len(), 144);
    let report = fs::read_to_string(format!("routes{table}.log")).unwrap();
    let mut rows = report
        .lines()
        .skip_while(|s| !s.starts_with("pairs "))
        .skip(1);
    let expected: Vec<_> = (0..=k)
        .map(|i| {
            let row: Vec<usize> = rows
                .next()
                .unwrap()
                .split_whitespace()
                .map(|v| v.parse().unwrap())
                .collect();
            assert_eq!(row.len(), 4);
            assert_eq!(row[0], i);
            row[2]
        })
        .collect();

    let ix = AeSym::new(true);
    let mut slots = vec![(4121835715, 0), (4124943795, 0), (4127405819, 0)];
    let mut ids: HashSet<_> = slots.iter().map(|p| p.0).collect();
    for line in fs::read_to_string(format!("thin{table}.txt"))
        .unwrap()
        .lines()
    {
        let (id, w) = line.split_once(' ').unwrap();
        let id: usize = id.parse().unwrap();
        let w: usize = w.parse().unwrap();
        assert!(ids.insert(id) && (1..=table).contains(&w));
        if w <= k {
            slots.push((id, w));
        }
    }

    // One side costs at most floor(K/2). By swapping sides and acting
    // by a class-preserving pair, move it to a decoded slot. The choice
    // of initial piece in each triple accounts for all 3^4 lifts.
    let mut low = Vec::new();
    let mut partners = HashMap::new();
    let tp = triple_pieces();
    for &(slot, w) in &slots {
        if 2 * w > k {
            continue;
        }
        let (a, e, b) = ix.decode(slot);
        let xa = mset().unrank(a);
        let labels = mset().unrank(e);
        for mut z in 0..81 {
            let mut offset = [0; 4];
            for i in &mut offset {
                *i = z % 3;
                z /= 3;
            }
            let ep = std::array::from_fn(|p| {
                let h = labels[p] as usize;
                let piece = tp[h][offset[h]];
                offset[h] = (offset[h] + 1 + ((b >> h) & 1) as usize) % 3;
                piece
            });
            let y = Cube {
                ep,
                xa,
                ..Cube::solved()
            }
            .conjugate(&SWAP_AB)
            .unwrap();
            let cy = Coords::of(&y);
            let key = (cy.e, cy.ebits);
            partners.entry(key).or_insert_with(Vec::new);
            low.push((key, y, w));
        }
    }
    // Only expand the partner centres when the edge key is requested.
    let s = syms();
    let es = edge_syms();
    assert_eq!(s.pairs.len(), 288);
    for &(slot, w) in &slots {
        let (a, e, b) = ix.decode(slot);
        let labels = mset().unrank(a);
        for &(g, t) in &s.pairs {
            let (g, t) = (g as usize, t as usize);
            if let Some(xs) = partners.get_mut(&es.apply_e(g, t, e, b)) {
                xs.push((s.apply_a(g, t, &labels), w));
            }
        }
    }
    for xs in partners.values_mut() {
        xs.sort_unstable();
        xs.dedup();
    }
    let mut seen = HashMap::new();
    let mut out = BTreeSet::new();
    let mut counts = vec![0usize; k + 1];
    let mut reps = 0;
    for (key, y, w) in low {
        for &(xa, v) in &partners[&key] {
            let cost = w + v;
            if cost > k {
                continue;
            }
            // Already in the swapped frame, which is in the same orbit.
            // Choose the same least (ep,xa,xb) as exceptions --bases.
            let raw = Cube { xa, ..y }.to_stickers();
            assert_eq!(raw, base(raw));
            let mut stabilizer = 0;
            let mut least = None;
            for g in ops {
                let t = base(g.apply(&raw));
                stabilizer += usize::from(t == raw);
                let c = Cube::from_stickers(&t).unwrap();
                let key = (c.ep, c.xa, c.xb);
                if least.as_ref().is_none_or(|&(old, _)| key < old) {
                    least = Some((key, t));
                }
            }
            assert!(stabilizer > 0 && 576 % stabilizer == 0);
            let weight = 576 / stabilizer;
            let (_, rep) = least.unwrap();
            if let Some(old) = seen.insert(rep, (cost, weight)) {
                assert_eq!(old, (cost, weight));
                continue;
            }
            counts[cost] += 960 * weight;
            if cost == 0 {
                for g in ops {
                    let t = base(g.apply(&rep));
                    assert!(direct.contains(&t));
                    out.insert(t);
                }
            } else {
                reps += 1;
                for g in &ops[..12] {
                    assert!(out.insert(base(g.apply(&rep))));
                }
            }
        }
    }
    assert_eq!(counts, expected);
    assert_eq!(counts[0], 960 * direct.len());
    assert!(direct.is_subset(&out));
    assert_eq!(out.len(), 144 + 12 * reps);
    eprintln!(
        "bases {} direct 144 remaining orbits {reps} retained {}",
        counts.iter().sum::<usize>() / 960,
        out.len()
    );
    let mut dst = BufWriter::new(std::io::stdout().lock());
    for t in out {
        dst.write_all(&t.map(|x| b'0' + x)).unwrap();
        dst.write_all(b"\n").unwrap();
    }
    dst.flush().unwrap();
}
