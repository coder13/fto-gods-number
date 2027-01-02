//! Uniform single-side entrance test. See UNIFORM.md for the derivation.
//! Run from data/upper with numeric depth-ten slot arguments.
//! This audits coverage relative to external input tables.
use omelettehedron::{
    chen::space::{space, Space},
    coord::{corners, move_tables, mset, triple_pieces, Coords, N_MSET},
    cube::Cube,
    geometry::A_FACES,
    prune::Table2,
    tables::{AeIndex, AeSym},
};
use rayon::prelude::*;
use std::{
    collections::{HashMap, HashSet},
    fs::File,
    io::{BufWriter, Read, Seek, SeekFrom, Write},
    time::Instant,
};
mod corner_products;
mod mixed31;
#[path = "uniform_pairs.rs"]
mod pairs;
#[path = "uniform_refine.rs"]
mod refine;
const N_C: usize = 11520;
type Perm = [u8; 12];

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
fn a_turns(s: &Space) -> [usize; 4] {
    A_FACES.map(|f| {
        s.pat
            .pmove
            .iter()
            .position(|&m| m as usize == 2 * f)
            .unwrap()
    })
}
fn corner_inverse(s: &Space) -> Vec<Perm> {
    let mut bp = vec![[255; 12]; N_C];
    bp[0] = std::array::from_fn(|i| i as u8);
    let mut queue = vec![0];
    let mut k = 0;
    while k < queue.len() {
        let i = queue[k];
        k += 1;
        for m in a_turns(s) {
            let j = s.corners.next[i][m] as usize;
            let p = perm(bp[i], s.pat.xb_src[m]);
            if bp[j][0] == 255 {
                bp[j] = p;
                queue.push(j);
            }
            assert_eq!(bp[j], p);
        }
    }
    assert_eq!(queue.len(), N_C);
    bp.into_iter().map(inverse).collect()
}

// In batch mode load and checksum the full distance table. The
// streaming mode serves individual queries with less memory.
// This is just a word finder. Actual membership is checked at the leaf.
// Distinct B site IDs track a gather permutation, so supply ordinary
// colours to the coordinate encoder, which does not need B for AE.
fn visit(ix: &AeSym, f: &mut File, db: Option<&Table2>, x: Cube, d: u8, out: &mut Vec<Cube>) {
    if d == 0 {
        out.push(x);
        return;
    }
    let coords = Coords::of(&Cube {
        xb: Cube::solved().xb,
        ..x
    });
    for m in 0..16 {
        let i = ix.index(&move_tables().apply(&coords, m));
        let v = if let Some(table) = db {
            table.get(i)
        } else {
            let mut b = [0];
            f.seek(SeekFrom::Start(128 + (i / 4) as u64)).unwrap();
            f.read_exact(&mut b).unwrap();
            (b[0] >> (2 * (i % 4))) & 3
        };
        if v == (d - 1) % 3 {
            visit(ix, f, db, x.apply(m), d - 1, out)
        }
    }
}
fn read(path: &str) -> Vec<u32> {
    std::fs::read(path)
        .unwrap()
        .chunks_exact(4)
        .map(|v| u32::from_le_bytes(v.try_into().unwrap()))
        .collect()
}
const SHORT: [usize; 11] = [1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 19];
fn main() {
    if std::env::args().nth(1).as_deref() == Some("--mixed31") {
        return mixed31::export();
    }
    if std::env::args().nth(1).as_deref() == Some("--check-products") {
        return corner_products::audit();
    }
    let t = Instant::now();
    let ix = AeSym::new(true);
    let mut f = File::open("phase1.bin").unwrap();
    let mut header = [0; 24];
    f.read_exact(&mut header).unwrap();
    assert_eq!(&header[..8], b"FTOPRUN2");
    assert_eq!(&header[8..16], &(ix.size() as u64).to_le_bytes());
    assert_eq!(&header[16..], &12u64.to_le_bytes());
    let s = space();
    let inv = corner_inverse(s);
    let a = read("anchors.bin");
    let mut args = std::env::args().skip(1).peekable();
    let default = "open-orbit9-repeat-away-counts15-96.bin";
    let mut db = default.to_string();
    let mut refine = false;
    let mut all_shapes = false;
    let mut export = None;
    let mut slots_file = None;
    let mut pairs_file = None;
    let mut residual_file = None;
    loop {
        match args.peek().map(String::as_str) {
            Some("--all-shapes") => {
                args.next();
                all_shapes = true;
            }
            Some("--residual") => {
                args.next();
                residual_file = Some(args.next().expect("missing residual output path"));
            }
            Some("--pairs") => {
                args.next();
                pairs_file = Some(args.next().expect("missing pair file"));
                refine = true;
            }
            Some("--plans") => {
                args.next();
                export = Some(args.next().expect("missing output path"));
            }
            Some("--slots") => {
                args.next();
                slots_file = Some(args.next().expect("missing input path"));
            }
            Some("--db") => {
                args.next();
                db = args.next().expect("missing count file");
            }
            Some("--refine") => {
                args.next();
                refine = true;
            }
            _ => break,
        }
    }
    let family = if all_shapes { "all" } else { "short" };
    let shapes: Vec<_> = if all_shapes {
        (0..27).collect()
    } else {
        SHORT.to_vec()
    };
    let limit = if all_shapes { 32 } else { 20 };
    let b = read(&db);
    let norm = 3 + 24 * 16 + 27 * 82 + 12 * 81;
    assert_eq!(a[0], 0x414e4331);
    assert_eq!(b.len(), 27 * N_MSET * 4);
    // Label mask 526334 is in label space, not in shape space.
    for q in 0..27 {
        let off = 3 + 24 * 16 + 82 * q;
        let labels = a[off + 1..off + 82]
            .iter()
            .fold(0u32, |acc, &j| acc | (1 << j));
        assert_eq!(SHORT.contains(&q), labels == 526334);
    }
    let sym = a.len() - 24 * N_MSET;
    let rank = sym - (1 << 24);
    assert_eq!(rank, norm + 58 * 37260 + N_C * 16 + N_C * 81 * 2);
    let mut masks = vec![0u32; 1 << 19];
    let mut start = vec![];
    for z in 0..N_MSET {
        if shapes
            .iter()
            .any(|&q| (0..24).any(|w| b[4 * (q * N_MSET + a[sym + w * N_MSET + z] as usize)] != 0))
        {
            let p = pack(mset().unrank(z as u32));
            assert_eq!(a[rank + p] as usize, z);
            masks[p >> 5] |= 1 << (p % 32);
            start.push(p as u32)
        }
    }
    if db == default && !all_shapes {
        assert_eq!(start.len(), 95247);
    }
    // For c^-1 = f^-1 k the simultaneous action of k and its colour
    // relabelling preserves the failure union. Check closure and the
    // exact partition of all inverse corners before using 960 rows.
    let mut cs = HashSet::new();
    for &(f, g) in &s.pat.sym_xb {
        let k: Perm = g[..12].try_into().unwrap();
        if !inv.contains(&k) {
            continue;
        }
        for &z in &start {
            let zz = mset().unrank(a[rank + z as usize]);
            let zz = pack(perm(zz, k).map(|v| f[v as usize]));
            assert_eq!(masks[zz >> 5] >> (zz % 32) & 1, 1);
        }
        for i in 0..960 {
            let ci = inv[s.corners.of_fixed[i] as usize];
            assert!(cs.insert(perm(ci, k)));
        }
    }
    assert_eq!(cs, inv.iter().copied().collect());
    assert_eq!(cs.len(), N_C);

    if refine {
        println!(
            "{family} union {} inverse corners {} setup omitted",
            start.len(),
            cs.len()
        );
        eprintln!("setup {:?}", t.elapsed());
    } else {
        println!(
            "{family} union {} inverse corners {} setup {:?}",
            start.len(),
            cs.len(),
            t.elapsed()
        );
    }
    let mut pairs = pairs_file.map(|path| pairs::Pairs::new(&path, start.len()));
    let args = if let Some(p) = &mut pairs {
        assert!(args.next().is_none() && slots_file.is_none() && export.is_none());
        p.slots()
    } else if let Some(path) = slots_file {
        assert!(args.next().is_none());
        std::fs::read_to_string(path)
            .unwrap()
            .split_whitespace()
            .map(String::from)
            .collect::<Vec<_>>()
    } else {
        args.collect::<Vec<_>>()
    };
    assert!(
        pairs.is_some() || !args.is_empty(),
        "provide depth-ten slot numbers"
    );
    let table = ((export.is_some() || pairs.is_some()) && args.len() >= 100).then(|| {
        let d = Table2::load(std::path::Path::new("phase1.bin"), ix.size()).unwrap();
        assert_eq!(d.hist.len(), 12);
        d
    });
    // The 81 lift checks depend only on the edge and A-centre
    // configuration, since the rotation fixes the B gather as well.
    let mut verified = HashSet::new();
    let mut plans = export.map(|path| {
        assert!(!refine);
        let mut file = BufWriter::new(File::create(path).unwrap());
        for n in [0x31534c50, args.len() as u32, start.len() as u32] {
            file.write_all(&n.to_le_bytes()).unwrap();
        }
        for z in &start {
            file.write_all(&z.to_le_bytes()).unwrap();
        }
        for u in 0..960 {
            file.write_all(&inv[s.corners.of_fixed[u] as usize])
                .unwrap();
        }
        file
    });
    let mut residual = residual_file.map(|file| {
        assert!(refine, "--residual requires --pairs or --refine");
        BufWriter::new(File::create(file).unwrap())
    });
    let checker = refine.then(|| {
        let clock = Instant::now();
        let r = refine::Refiner::new(&a, &b, norm, rank, sym, &inv, s);
        eprintln!("refine setup {:?}", clock.elapsed());
        r
    });
    let parallel = plans.is_some()
        && table.is_some()
        && std::env::var("RAYON_NUM_THREADS")
            .ok()
            .and_then(|x| x.parse::<usize>().ok())
            .unwrap_or(1)
            > 1;
    let expand = |arg: &String, file: &mut File| {
        let slot = arg.parse().unwrap();
        let (xa, e, bb) = ix.decode(slot);
        let tp = triple_pieces();
        let labels = mset().unrank(e);
        let mut j = [0; 4];
        let ep = std::array::from_fn(|p| {
            let h = labels[p] as usize;
            let v = tp[h][j[h]];
            j[h] = (j[h] + 1 + ((bb >> h) & 1) as usize) % 3;
            v
        });
        let x = Cube {
            ep,
            xa: mset().unrank(xa),
            xb: std::array::from_fn(|i| i as u8),
            ..Cube::solved()
        };
        assert_eq!(
            ix.index(&Coords::of(&Cube {
                xb: Cube::solved().xb,
                ..x
            })),
            slot
        );
        let mut out = vec![];
        visit(&ix, file, table.as_ref(), x, 10, &mut out);
        (slot, x, out)
    };
    let tp = triple_pieces();
    for batch in args.chunks(if parallel { 256 } else { 1 }) {
        // Only use cloned handles with an in-memory table, so no shared seeks occur.
        let expanded: Vec<_> = if parallel {
            batch
                .par_iter()
                .map_init(|| f.try_clone().unwrap(), |file, arg| expand(arg, file))
                .collect()
        } else {
            vec![expand(&batch[0], &mut f)]
        };
        for (slot, x, out) in expanded {
            let mut routes = vec![];
            let mut maps = HashMap::new();
            for &y in &out {
                let cfg = s.id(&y).unwrap();
                let q = s.pat.of_cfg[cfg as usize] as usize;
                let shape = a[norm + 58 * q] >> 8;
                if !shapes.contains(&(shape as usize)) {
                    continue;
                }
                let r = s.rot[cfg as usize] as usize;
                let mut pad = [0; 16];
                pad[..12].copy_from_slice(&y.xb);
                let pre = s.pattern_xb(cfg, &pad)[..12].try_into().unwrap();
                let pc0 = s.corners.of_fixed[r * 960 + corners().id(&y) as usize] as usize;
                let d = perm(pre, inv[pc0]);
                if !routes.contains(&d) {
                    routes.push(d);
                    maps.insert(d, y);
                }
            }
            println!("slot {slot} distinct {family} D {}", routes.len());
            if let Some(file) = &mut plans {
                file.write_all(&u32::try_from(slot).unwrap().to_le_bytes())
                    .unwrap();
                file.write_all(&(routes.len().min(limit) as u32).to_le_bytes())
                    .unwrap();
            }
            if routes.is_empty() {
                assert!(pairs.is_none());
                println!("slot {slot} unresolved (no {family} route)");
                if refine {
                    println!("slot {slot} refine unavailable");
                }
                continue;
            }
            let mut hs = vec![routes.remove(0)];
            // Deterministic farthest-first Hamming ordering is only a heuristic.
            // Update each remaining minimum only against the most recent selection.
            let mut nearest = vec![usize::MAX; routes.len()];
            while !routes.is_empty() && hs.len() < limit {
                let h = hs.last().unwrap();
                for (route, distance) in routes.iter().zip(&mut nearest) {
                    *distance =
                        (*distance).min(h.iter().zip(route).filter(|(u, v)| u != v).count());
                }
                let k = (0..routes.len()).max_by_key(|&k| nearest[k]).unwrap();
                nearest.remove(k);
                hs.push(routes.remove(k))
            }
            // Cyclic piece relabellings commute with the word. Check each
            // endpoint really stays in the selected family with unchanged D.
            for d in &hs {
                let base = maps[d];
                let frame = s.rot[s.id(&base).unwrap() as usize];
                if verified.contains(&(base.xa, base.ep)) {
                    continue;
                }
                let mut orbit = Vec::with_capacity(81);
                for mut lift in 0usize..81 {
                    let mut pe = [0u8; 12];
                    for f in 0..4 {
                        for j in 0..3 {
                            pe[tp[f][j] as usize] = tp[f][(j + lift % 3) % 3];
                        }
                        lift /= 3;
                    }
                    let y = Cube {
                        ep: base.ep.map(|v| pe[v as usize]),
                        ..base
                    };
                    let cfg = s.id(&y).unwrap();
                    assert_eq!(s.rot[cfg as usize], frame);
                    orbit.push((y.xa, y.ep));
                    let q = s.pat.of_cfg[cfg as usize] as usize;
                    let shape = a[norm + 58 * q] >> 8;
                    assert!(shapes.contains(&(shape as usize)));
                    assert_ne!(a[norm + 58 * q] & 255, 0);
                    let r = s.rot[cfg as usize] as usize;
                    let mut pad = [0; 16];
                    pad[..12].copy_from_slice(&y.xb);
                    let pre = s.pattern_xb(cfg, &pad)[..12].try_into().unwrap();
                    let pc0 = s.corners.of_fixed[r * 960 + corners().id(&y) as usize] as usize;
                    assert_eq!(*d, perm(pre, inv[pc0]));
                }
                verified.extend(orbit);
            }
            // For z = Xb D_0 c^-1, every later test is z (c D_0^-1 D_i c^-1).
            let first = inverse(hs.remove(0));
            for h in &mut hs {
                *h = perm(first, *h)
            }
            if let Some(file) = &mut plans {
                file.write_all(&first).unwrap();
                for h in &hs {
                    file.write_all(h).unwrap();
                }
                continue;
            }
            if let Some(p) = &mut pairs {
                let (n, rows) = p.consume(slot, first, &hs, s, &inv, &masks, &a[rank..sym]);
                checker
                    .as_ref()
                    .unwrap()
                    .run(slot, x, first, &out, &rows, n, &mut residual);
                continue;
            }
            let timer = Instant::now();
            let mut live = vec![0; start.len()];
            let mut hist = vec![0usize; hs.len()];
            let mut rem = 0;
            let mut survivors = Vec::new();
            for u in 0..960 {
                let ci = inv[s.corners.of_fixed[u] as usize];
                let c = inverse(ci);
                live.copy_from_slice(&start);
                let mut n = live.len();
                for (j, &h) in hs.iter().enumerate() {
                    let p = perm(perm(c, h), ci);
                    let mut next = 0;
                    // A permutation on packed 2-bit sites distributes over OR.
                    // Tabulate images of three bytes for long lists only.
                    if n > 500 {
                        let g = inverse(p);
                        let mut lut = [[0u32; 256]; 3];
                        for k in 0..3 {
                            for x in 1usize..256 {
                                let i = x.trailing_zeros() as usize;
                                lut[k][x] = lut[k][x & (x - 1)]
                                    | (1 << (2 * g[k * 4 + i / 2] as usize + i % 2))
                            }
                        }
                        for i in 0..n {
                            let z = live[i] as usize;
                            let v = (lut[0][z & 255] | lut[1][(z >> 8) & 255] | lut[2][z >> 16])
                                as usize;
                            live[next] = z as u32;
                            next += ((masks[v >> 5] >> (v % 32)) & 1) as usize
                        }
                    } else {
                        for i in 0..n {
                            let z = live[i];
                            let v = p
                                .iter()
                                .rev()
                                .fold(0usize, |m, &k| 4 * m + ((z >> (2 * k)) & 3) as usize);
                            live[next] = z;
                            next += ((masks[v >> 5] >> (v % 32)) & 1) as usize
                        }
                    }
                    n = next;
                    hist[j] += n;
                    if n == 0 {
                        break;
                    }
                }
                rem += n;
                if refine && n > 0 {
                    // At most 960 * 369600 bits, including for a one-route slot.
                    let mut bits = vec![0u64; N_MSET.div_ceil(64)];
                    for &z in &live[..n] {
                        let id = a[rank + z as usize] as usize;
                        bits[id / 64] |= 1 << (id % 64);
                    }
                    survivors.push((u, bits));
                }
            }
            if let Some(checker) = &checker {
                eprintln!("slot {slot} sieve {:?}", timer.elapsed());
                println!(
                    "slot {slot} sieve omitted remaining {rem} histogram from route two {:?}",
                    hist
                );
                checker.run(slot, x, first, &out, &survivors, rem, &mut residual);
            } else {
                println!(
                    "slot {slot} sieve {:?} remaining {rem} histogram from route two {:?}",
                    timer.elapsed(),
                    hist
                );
            }
        }
    }
    if let Some(mut f) = residual {
        f.flush().unwrap();
    }
    if let Some(mut p) = pairs {
        p.finish();
    }
    if let Some(mut file) = plans {
        file.flush().unwrap();
    }
}
