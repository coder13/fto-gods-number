// Default: all simultaneous d11 cases. With a mask directory: extended filter.
use omelettehedron::{
    coord::{corners, mset, triple_pieces, Coords},
    cube::{Cube, MoveSet, SWAP_AB},
    geometry::transpose,
    notation::{apply_physical, format_moves, is_solved_physical, Frame},
    search::{solve, Limits, Report},
    sym::{edge_syms, syms},
    tables::{AeIndex, AeSym, Tables},
};
use std::{collections::BTreeSet, io::Write, time::Instant};
fn main() {
    let start = Instant::now();
    let ix = AeSym::new(true);
    let mut ae = BTreeSet::new();
    let args: Vec<_> = std::env::args().collect();
    let mut ids = vec![4121835715, 4124943795, 4127405819];
    let extra = args.len() > 1;
    let through = args
        .iter()
        .position(|x| x == "--through")
        .map(|i| args[i + 1].parse::<usize>().unwrap());
    let table = args.iter().position(|x| x == "--extended").map(|i| {
        let k = args[i + 1].parse::<usize>().unwrap();
        assert!(through.is_some() && (33..=64).contains(&k));
        k
    });
    let thin = through.is_some() || args.iter().any(|x| x == "--thin");
    let limit = through.unwrap_or(12);
    let table_limit = table.unwrap_or(if through.is_some() { 32 } else { 12 });
    let added = args.iter().any(|x| x == "--new");
    let selection = args.iter().position(|x| x == "--mask").map(|i| {
        let mask = args[i + 1].parse::<u32>().unwrap();
        let size = args[i + 2].parse::<usize>().unwrap();
        assert!(!thin && mask > 0 && mask < 1 << 27 && mask & 1 == 0);
        assert!(args
            .iter()
            .any(|x| x == "--bases" || x == "--enumerate" || x == "--ae"));
        (mask, size)
    });
    assert!(!added || through.is_some());
    // Both projections need eleven moves even with unrestricted approaches
    // to the short family. Count independently of uniform_mass's orbit join.
    let single = args.get(1).map(String::as_str) == Some("--short-one");
    let far = single || args.get(1).map(String::as_str) == Some("--short-eleven");
    let mut eleven = BTreeSet::new();
    let mut goal = if far {
        assert!(!thin && selection.is_none() && !args.iter().any(|x| x == "--exclude"));
        assert!(args.iter().any(|x| x == "--bases" || x == "--compact" || x == "--ae"));
        if single { 88_807_680 } else { 57_565_440 }
    } else if through.is_some() {
        // Compare the independent join of physical colourings to the
        // histogram before exporting any bases for transfer.
        assert!((if table.is_some() { 0 } else { 12 }..=table_limit).contains(&limit));
        assert!(args.iter().any(|x| x == "--bases" || x == "--enumerate"));
        let report = std::fs::read_to_string(format!("routes{}.log", table_limit)).unwrap();
        let mut it = report
            .lines()
            .skip_while(|s| !s.starts_with("pairs "))
            .skip(1);
        (0..=limit)
            .map(|i| {
                let row: Vec<_> = it.next().unwrap().split_whitespace().collect();
                assert_eq!(row.len(), 4);
                assert_eq!(row[0].parse::<usize>().unwrap(), i);
                if added && i <= 12 {
                    0
                } else {
                    row[2].parse::<usize>().unwrap()
                }
            })
            .sum()
    } else if thin {
        2833920
    } else if let Some((_, size)) = selection {
        size
    } else if extra {
        4780800
    } else {
        138240
    };
    let mut costs = std::collections::HashMap::new();
    if far {
        let ranks = std::fs::read(&args[2]).unwrap();
        let paths = if single { std::fs::read(&args[3]).unwrap() } else { Vec::new() };
        let mut at = 0;
        assert_eq!(ranks.len() * 2, ix.size());
        let original = std::mem::take(&mut ids);
        for (i, &x) in ranks.iter().enumerate() {
            for k in 0..2 {
                let d = (x >> (4 * k)) & 15;
                assert!(d <= 11);
                if d == 11 {
                    ids.push(2 * i + k);
                    eleven.insert(2 * i + k);
                } else if single && d == 10 {
                    assert_ne!(paths[at], 0);
                    if paths[at] == 1 {
                        ids.push(2 * i + k);
                    }
                    at += 1;
                }
            }
        }
        assert_eq!(at, paths.len());
        assert!(original.iter().all(|i| eleven.contains(i)));
        assert_eq!(eleven.len(), 125);
        for &id in &ids {
            let mut equivalents = Vec::new();
            ix.equivalents(id, &mut equivalents);
            assert!(equivalents.iter().all(|j| ids.contains(j)));
        }
    } else if thin {
        let name = if through.is_some() {
            format!("thin{}.txt", table_limit)
        } else {
            "thin.txt".into()
        };
        for line in std::fs::read_to_string(name).unwrap().lines() {
            let (i, w) = line.split_once(' ').unwrap();
            let slot = i.parse::<usize>().unwrap();
            let count = w.parse::<usize>().unwrap();
            assert!((1..=table_limit).contains(&count));
            if count > limit {
                continue;
            }
            assert_eq!(costs.insert(slot, count), None);
            ids.push(slot);
        }
    } else if extra {
        let ds: Vec<_> = (0..4)
            .map(|i| std::fs::read(format!("{}/mask{i}.bin", args[1])).unwrap())
            .collect();
        for (k, c) in ds[0].chunks_exact(5).enumerate() {
            let m = u32::from_le_bytes([c[4], ds[1][k], ds[2][k], ds[3][k]]);
            if m & selection.map_or(76929280, |x| x.0) == 0 {
                ids.push(u32::from_le_bytes(c[..4].try_into().unwrap()) as usize);
            }
        }
    }
    let mut basecost = std::collections::HashMap::new();
    let mut byedge = std::collections::HashMap::new();
    for &id in &ids {
        let cost = costs.get(&id).copied().unwrap_or(0usize);
        let (a, e, b) = ix.decode(id);
        for &(g, t) in &syms().pairs {
            let (g, t) = (g as usize, t as usize);
            let labels = syms().apply_a(g, t, &mset().unrank(a));
            let (r, h) = edge_syms().apply_e(g, t, e, b);
            byedge
                .entry((r, h))
                .or_insert_with(Vec::new)
                .push((labels, cost));
            // The two costs add. One side must be at or below half
            // the limit, so only that side needs the 81 exact lifts.
            if thin && cost * 2 > limit {
                continue;
            }
            ae.insert((labels, r, h));
            if thin {
                if let Some(old) = basecost.insert((labels, r, h), cost) {
                    assert_eq!(old, cost);
                }
            }
        }
    }
    for rows in byedge.values_mut() {
        rows.sort_unstable();
        rows.dedup();
    }
    let count: usize = byedge.values().map(Vec::len).sum();
    eprintln!("uncovered AE states {count}");
    if far {
        assert_eq!(count, if single { 24072 } else { 9384 });
        assert_eq!(ae.len(), count);
        for &(xa, e, ebits) in &ae {
            let a = mset().rank(&xa);
            assert!(ids.contains(&ix.index(&Coords { a, e, ebits, c: 0, b: 0 })));
        }
    }
    if !extra {
        assert_eq!(ae.len(), 96);
    }
    let export = args.iter().any(|x| x == "--ae");
    if export {
        assert!(extra && !thin);
        assert_eq!(ae.len(), count);
        match selection.map(|s| s.0) {
            None if far => assert_eq!(count, if single { 24072 } else { 9384 }),
            None => assert_eq!(count, 6660),
            Some(526334) => assert_eq!(count, 4932),
            Some(133691392) => assert_eq!(count, 648),
            Some(_) => (),
        }
    }
    let tp = triple_pieces();
    let mut bases = BTreeSet::new();
    for &(xa, e, b) in &ae {
        let labels = mset().unrank(e);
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
            let c = Cube {
                ep,
                xa,
                ..Cube::solved()
            };
            if export {
                for v in c.to_stickers() {
                    print!("{v}");
                }
                println!();
                break;
            }
            let y = c.conjugate(&SWAP_AB).unwrap();
            let cy = Coords::of(&y);
            if let Some(xs) = byedge.get(&(cy.e, cy.ebits)) {
                for &(x, other) in xs {
                    if thin
                        && (basecost[&(xa, e, b)] + other > limit
                            || added && basecost[&(xa, e, b)] + other <= 12)
                    {
                        continue;
                    }
                    let xb = Cube { xa: x, ..y }
                        .conjugate(&transpose(&SWAP_AB))
                        .unwrap()
                        .xb;
                    bases.insert((ep, xa, xb));
                    if thin && other * 2 > limit {
                        let reverse = Cube { xa: x, ..y };
                        bases.insert((reverse.ep, reverse.xa, reverse.xb));
                    }
                }
            }
        }
    }
    if export {
        return;
    }
    eprintln!("uncovered bases {} {:?}", bases.len(), start.elapsed());
    assert_eq!(bases.len() * 960, goal);
    if single {
        // Remove precisely the previously checked double-eleven cases.
        bases.retain(|&(ep, xa, xb)| {
            let x = Cube { ep, xa, xb, ..Cube::solved() };
            [x, x.conjugate(&SWAP_AB).unwrap()].iter().any(|z| {
                !eleven.contains(&ix.index(&Coords::of(z)))
            })
        });
        goal -= 57_565_440;
        assert_eq!(bases.len() * 960, goal);
        eprintln!("single-path bases {} positions {goal}", bases.len());
    }
    if let Some(i) = args.iter().position(|s| s == "--exclude") {
        assert!(selection.is_some());
        for line in std::fs::read_to_string(&args[i + 1]).unwrap().lines() {
            let raw: [u8; 72] = line
                .bytes()
                .map(|v| v - b'0')
                .collect::<Vec<_>>()
                .try_into()
                .unwrap();
            let c = Cube::from_stickers(&raw).unwrap();
            if bases.remove(&(c.ep, c.xa, c.xb)) {
                goal -= 960;
            }
        }
        eprintln!("remaining bases {} positions {goal}", bases.len());
    }
    // Export the positions before the corner product and orbit reduction.
    // The independent native check in extended_check.py rebuilds both.
    if args.iter().any(|x| x == "--bases") {
        assert!(extra);
        for (ep, xa, xb) in bases {
            let c = Cube {
                ep,
                xa,
                xb,
                ..Cube::solved()
            };
            for v in c.to_stickers() {
                print!("{v}");
            }
            println!();
        }
        return;
    }
    use omelettehedron::{
        cube::defs,
        geometry::{
            det, face_of_normal, mat_mul, mat_vec, octahedral_group, rotation_group, FACES,
        },
        notation::{parse_moves, PhysMove},
    };

    use std::sync::atomic::{AtomicUsize, Ordering};
    let perms: Vec<_> = octahedral_group()
        .iter()
        .map(|g| {
            let col = FACES.map(|v| face_of_normal(mat_vec(g, v)) as u8);
            let pos: Vec<_> = rotation_group()
                .iter()
                .map(|r| {
                    let u = mat_mul(r, g);
                    (
                        defs().sm.whole(&u),
                        FACES.map(|v| face_of_normal(mat_vec(&u, v))),
                        det(&u) < 0,
                    )
                })
                .collect();
            (col, pos)
        })
        .collect();
    if args.iter().any(|x| x == "--compact") {
        // Only a byte per position. For each corner and each colour map there
        // is exactly one frame restoring the reference corner. The action on
        // non-corner stickers depends on that frame but not on the corner.
        use std::collections::HashMap;
        assert!(args.iter().any(|x| x == "--enumerate"));
        let transforms: Vec<_> = perms
            .iter()
            .flat_map(|(col, ops)| ops.iter().map(move |(p, _, _)| (col, p)))
            .collect();
        let apply = |s: &[u8; 72], g: usize| {
            let (col, p) = transforms[g];
            let mut y = [0; 72];
            for i in 0..72 {
                y[p[i]] = col[s[i] as usize];
            }
            y
        };
        let fixed = defs().corner_slots;
        let key = |s: &[u8; 72]| -> [u8; 24] { std::array::from_fn(|i| s[fixed[i / 4][i % 4]]) };
        let clear = |mut s: [u8; 72]| {
            for &j in fixed.iter().flatten() {
                s[j] = 0;
            }
            s
        };
        let tips: Vec<_> = corners()
            .id_to_state
            .iter()
            .map(|&(cp, co)| {
                Cube {
                    cp,
                    co,
                    ..Cube::solved()
                }
                .to_stickers()
            })
            .collect();
        let ids: HashMap<_, _> = tips.iter().enumerate().map(|(i, t)| (key(t), i)).collect();
        assert_eq!(ids.len(), 960);
        let frames: Vec<_> = tips
            .iter()
            .map(|t| {
                let mut ops = vec![];
                for g in 0..576 {
                    if let Some(&v) = ids.get(&key(&apply(t, g))) {
                        ops.push((g, v));
                    }
                }
                assert_eq!(ops.len(), 48);
                assert!(ops.iter().enumerate().all(|(i, (g, _))| i == g / 12));
                ops
            })
            .collect();
        let base: Vec<_> = bases
            .into_iter()
            .map(|(ep, xa, xb)| {
                clear(
                    Cube {
                        ep,
                        xa,
                        xb,
                        ..Cube::solved()
                    }
                    .to_stickers(),
                )
            })
            .collect();
        let index: HashMap<_, _> = base
            .iter()
            .copied()
            .enumerate()
            .map(|(i, s)| (s, i))
            .collect();
        assert_eq!(index.len() * 960, goal);
        let mut done = vec![false; goal];
        let mut results = vec![];
        for (j, s) in base.iter().enumerate() {
            if done[960 * j..960 * j + 960].iter().all(|v| *v) {
                continue;
            }
            let moved: Vec<_> = (0..576).map(|g| index[&clear(apply(s, g))]).collect();
            for (c, ops) in frames.iter().enumerate() {
                if done[960 * j + c] {
                    continue;
                }
                let mut images = vec![];
                let mut least = [255u8; 72];
                for &(g, tip) in ops {
                    let to = moved[g];
                    let id = 960 * to + tip;
                    if done[id] {
                        assert!(images.contains(&id));
                        continue;
                    }
                    images.push(id);
                    done[id] = true;
                    let mut y = base[to];
                    for &k in fixed.iter().flatten() {
                        y[k] = tips[tip][k];
                    }
                    least = least.min(y);
                }
                assert!(done[960 * j + c]);
                results.push((least, images.len()));
            }
        }
        assert!(done.iter().all(|x| *x));
        results.sort_unstable();
        eprintln!("{} orbits {:?}", results.len(), start.elapsed());
        let mut out = std::io::BufWriter::new(std::io::stdout().lock());
        for (s, n) in results {
            out.write_all(&s.map(|v| b'0' + v)).unwrap();
            writeln!(out, " {n}").unwrap();
        }
        out.flush().unwrap();
        return;
    }
    let mut pending = BTreeSet::new();
    for (ep, xa, xb) in bases {
        for &(cp, co) in &corners().id_to_state {
            let c = Cube { ep, xa, xb, cp, co };
            pending.insert(c.to_stickers());
        }
    }
    assert_eq!(pending.len(), goal);
    let mut reps = vec![];
    while let Some(&s) = pending.first() {
        let mut images = vec![];
        for (col, per) in &perms {
            let mut n = 0;
            for (p, f, flip) in per {
                let mut y = [0; 72];
                for i in 0..72 {
                    y[p[i]] = col[s[i] as usize];
                }
                let home = defs().corner_slots[0];
                if home.iter().all(|&j| y[j] == (j / 9) as u8) {
                    n += 1;
                    if pending.remove(&y) {
                        images.push((y, *f, *flip));
                    } else {
                        assert!(images.iter().any(|t| t.0 == y));
                    }
                }
            }
            assert_eq!(n, 1);
        }
        reps.push((s, images));
    }
    eprintln!("{} orbits {:?}", reps.len(), start.elapsed());
    if args.iter().any(|a| a == "--enumerate") {
        for (s, images) in &reps {
            for v in s {
                print!("{v}");
            }
            println!(" {}", images.len());
        }
        return;
    }
    let t = Tables::load(
        std::path::Path::new("local-tables"),
        ix,
        MoveSet::FACE,
        false,
    )
    .unwrap();
    let limits = Limits {
        max_length: Some(30),
        ..Limits::default()
    };
    let count = AtomicUsize::new(0);
    std::fs::create_dir_all("exception-cache").unwrap();
    let results = std::thread::scope(|scope| {
        let mut workers = Vec::new();
        for offset in 0..6 {
            let sub = reps.iter().skip(offset).step_by(6);
            let (t, limits, count) = (&t, &limits, &count);
            workers.push(scope.spawn(move || {
                let one = rayon::ThreadPoolBuilder::new()
                    .num_threads(1)
                    .stack_size(8 << 20)
                    .build()
                    .unwrap();
                sub.map(|(s, images)| {
                    let name = format!(
                        "exception-cache/{}",
                        s.iter().map(|v| char::from(b'0' + v)).collect::<String>()
                    );
                    let sol = if let Ok(line) = std::fs::read_to_string(&name) {
                        parse_moves(&line).unwrap()
                    } else {
                        let sol = one.install(|| {
                            solve(
                                &t,
                                Cube::from_stickers(s).unwrap(),
                                Frame::identity(),
                                &limits,
                                Report::Quiet,
                            )
                            .solution
                            .unwrap()
                        });
                        std::fs::write(format!("{name}.part"), format_moves(&sol)).unwrap();
                        std::fs::rename(format!("{name}.part"), &name).unwrap();
                        sol
                    };
                    assert!(sol.len() <= 30 && is_solved_physical(&apply_physical(s, &sol)));
                    let n = count.fetch_add(1, Ordering::Relaxed) + 1;
                    if n % 100 == 0 || n == 10 {
                        eprintln!("orbits {n} {:?}", start.elapsed());
                    }
                    images
                        .iter()
                        .map(|(y, f, flip)| {
                            let mapped: Vec<_> = sol
                                .iter()
                                .map(|m| PhysMove::face(f[m.face], m.cw ^ flip))
                                .collect();
                            assert!(is_solved_physical(&apply_physical(y, &mapped)));
                            (*y, mapped)
                        })
                        .collect::<Vec<_>>()
                })
                .collect::<Vec<_>>()
            }));
        }
        workers
            .into_iter()
            .flat_map(|w| w.join().unwrap())
            .collect::<Vec<_>>()
    });
    let mut out = std::io::BufWriter::new(std::io::stdout());
    let mut hist = [0; 33];
    let mut num = 0;
    for (s, sol) in results.into_iter().flatten() {
        hist[sol.len()] += 1;
        num += 1;
        for v in s {
            write!(out, "{v}").unwrap();
        }
        writeln!(out, "\t{}", format_moves(&sol)).unwrap();
    }
    assert_eq!(num, goal);
    out.flush().unwrap();
    eprintln!("solved {num} {:?} {hist:?}", start.elapsed());
}
