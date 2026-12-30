// Pass the directory of the four GPU mask files as the first argument.
use omelettehedron::{
    chen::relaxed::relaxed_targets,
    coord::{edge_chirality, move_tables, mset, triple_pieces, Coords, N_ECOSET},
    cube::{Cube, SWAP_AB},
    prune::Table2,
    sym::{edge_syms, syms},
    tables::{AeIndex, AeSym},
};
use rayon::prelude::*;
use std::{
    fs,
    io::{BufWriter, Write},
    path::Path,
};

fn children(ix: &AeSym, i: usize) -> [usize; 16] {
    let (a, e, ebits) = ix.decode(i);
    let x = Coords {
        a,
        e,
        ebits,
        c: 0,
        b: 0,
    };
    let mt = move_tables();
    std::array::from_fn(|m| ix.index(&mt.apply(&x, m)))
}
// Compute all shortest terminal labels again using the CPU distance residues.
fn recur(ix: &AeSym, t: &Table2, goals: &[usize], i: usize, d: u8) -> u32 {
    if d == 0 {
        return 1 << goals.binary_search(&i).unwrap();
    }
    children(ix, i)
        .iter()
        .filter(|&&j| t.get(j) == (d - 1) % 3)
        .fold(0, |acc, &j| acc | recur(ix, t, goals, j, d - 1))
}
fn main() {
    let dir = std::env::args().nth(1).unwrap();
    let ix = AeSym::new(true);
    let goals = relaxed_targets(&ix);
    let t = Table2::load(Path::new("phase1.bin"), ix.size()).unwrap();
    if dir == "--removed" {
        // Only the noncorner rows are needed. Recompute each endpoint
        // mask independently of the packed GPU masks in the joint file.
        use std::collections::{BTreeMap, BTreeSet, HashMap};
        let mut seen = BTreeSet::new();
        let mut cache = HashMap::new();
        let mut hist = BTreeMap::new();
        for line in fs::read_to_string("combined-bases.txt").unwrap().lines() {
            let raw: [u8; 72] = line
                .bytes()
                .map(|v| v - b'0')
                .collect::<Vec<_>>()
                .try_into()
                .unwrap();
            let x = Cube::from_stickers(&raw).unwrap();
            assert!(seen.insert((x.ep, x.xa, x.xb)));
            let mut mask = 0;
            for z in [x, x.conjugate(&SWAP_AB).unwrap()] {
                let slot = ix.index(&Coords::of(&z));
                if [4121835715usize, 4124943795, 4127405819].contains(&slot) {
                    continue;
                }
                assert_eq!(t.get(slot), 1);
                let m = *cache
                    .entry(slot)
                    .or_insert_with(|| recur(&ix, &t, &goals, slot, 10));
                assert_ne!(m, 0);
                mask |= m;
            }
            *hist.entry(mask).or_insert(0u64) += 960;
        }
        // Older direct set, through 20 signatures, or through 32.
        let expected = std::env::args()
            .nth(2)
            .map(|n| n.parse().unwrap())
            .unwrap_or(7788);
        assert_eq!(seen.len(), expected);
        assert_eq!(hist[&0], 138240);
        assert_eq!(
            hist.iter()
                .filter(|(m, _)| **m & 76929280 == 0)
                .map(|(_, v)| v)
                .sum::<u64>(),
            4780800
        );
        for (m, n) in hist {
            println!("{m} {n}");
        }
        return;
    }
    let mut weight = vec![0u32; ix.cls.rep.len()];
    for c in ix.cls.sym.iter() {
        weight[(c & 65535) as usize] += 1;
    }
    let data: Vec<_> = (0..4)
        .map(|i| fs::read(format!("{dir}/mask{i}.bin")).unwrap())
        .collect();
    let mut tail: Vec<_> = data[0]
        .chunks_exact(5)
        .enumerate()
        .map(|(k, c)| {
            let i = u32::from_le_bytes(c[..4].try_into().unwrap());
            let m = u32::from_le_bytes([c[4], data[1][k], data[2][k], data[3][k]]);
            (i, m)
        })
        .collect();
    assert_eq!(tail.len(), 25085166);
    let mut last: Vec<_> = tail
        .par_iter()
        .enumerate()
        .flat_map_iter(|(k, &(i, m))| {
            let i = i as usize;
            assert_eq!(t.get(i), 1);
            if k % 997 == 0 || m.count_ones() <= 4 {
                assert_eq!(m, recur(&ix, &t, &goals, i, 10), "slot {i}");
            }
            children(&ix, i)
                .into_iter()
                .filter(|&j| t.get(j) == 2)
                .map(|j| j as u32)
        })
        .collect();
    last.sort_unstable();
    last.dedup();
    assert_eq!(last.len(), 3);
    println!(
        "depth 11 slots {last:?}, CPU rechecked {} masks",
        tail.iter()
            .enumerate()
            .filter(|(k, (_, m))| k % 997 == 0 || m.count_ones() <= 4)
            .count()
    );
    tail.extend(last.into_iter().map(|i| (i, 0)));
    let mut oid = vec![usize::MAX; N_ECOSET];
    let mut sizes = vec![];
    let mut reps = vec![];
    let es = edge_syms();
    for i in 0..N_ECOSET {
        if oid[i] != usize::MAX {
            continue;
        }
        let (_, e, b) = ix.decode(i);
        let mut count = 0u32;
        for &(g, t) in &syms().pairs {
            let (f, h) = es.apply_e(g as usize, t as usize, e, b);
            let j = f as usize * 8 + (h & 7) as usize;
            if oid[j] == usize::MAX {
                oid[j] = sizes.len();
                count += 1
            }
            assert_eq!(oid[j], sizes.len());
        }
        reps.push((e, b));
        sizes.push(count);
    }
    println!("edge orbits {}", sizes.len());
    let mut by = vec![vec![]; sizes.len()];
    for (i, m) in tail {
        by[oid[i as usize % N_ECOSET]].push((m, weight[i as usize / N_ECOSET]));
    }
    let mut out = BufWriter::new(fs::File::create(format!("{dir}/joint.bin")).unwrap());
    let mut emit = |x: u32| out.write_all(&x.to_le_bytes()).unwrap();
    emit(sizes.len() as u32);
    let tp = triple_pieces();
    let mut all = vec![];
    let mut both = vec![];
    let mut d11 = vec![];
    for (k, mut v) in by.into_iter().enumerate() {
        v.sort_unstable();
        let mut entries = vec![];
        let mut n = 0;
        while n < v.len() {
            let m = v[n].0;
            let mut w = 0;
            while n < v.len() && v[n].0 == m {
                w += v[n].1;
                n += 1
            }
            assert_eq!(w % sizes[k], 0);
            entries.push((m, w / sizes[k]));
        }
        both.push(entries.iter().map(|p| p.1 as u64).sum::<u64>());
        d11.push(entries.iter().find(|p| p.0 == 0).map_or(0, |p| p.1 as u64));
        emit(sizes[k]);
        emit(entries.len() as u32);
        for (m, n) in entries {
            emit(m);
            emit(n);
        }
        let (e, b) = reps[k];
        let labels = mset().unrank(e);
        let mut adj = vec![];
        for mut z in 0..81 {
            let mut a = [0; 4];
            for f in &mut a {
                *f = z % 3;
                z /= 3;
            }
            let ep = std::array::from_fn(|p| {
                let h = labels[p] as usize;
                let v = tp[h][a[h]];
                a[h] = (a[h] + 1 + ((b >> h) & 1) as usize) % 3;
                v
            });
            let cube = Cube {
                ep,
                ..Cube::solved()
            };
            assert_eq!(edge_chirality(&ep), b);
            let swap = cube.conjugate(&SWAP_AB).unwrap();
            let j = oid
                [mset().rank(&swap.etri()) as usize * 8 + (edge_chirality(&swap.ep) & 7) as usize];
            emit(j as u32);
            adj.push(j);
        }
        all.push(adj);
    }
    out.flush().unwrap();
    for counts in [both, d11] {
        let total: u64 = all
            .iter()
            .enumerate()
            .map(|(k, adj)| {
                counts[k] * (sizes[k] as u64) * adj.iter().map(|&j| counts[j]).sum::<u64>()
            })
            .sum();
        println!("joint positions {}", total * 960);
    }
}
