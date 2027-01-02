// Test actual ten-move entrances against right-orbit coverage evidence.
// The binary counts are external evidence. We do not treat them as Lean data.
use super::*;
use omelettehedron::{
    coord::{corners, move_tables},
    cube::SWAP_AB,
    prune::Table2,
};
use std::{collections::HashSet, fs, path::Path};

#[path = "partial.rs"]
mod partial;
#[path = "spatial.rs"]
mod spatial;

pub(super) fn corner_inverse(s: &Space) -> Vec<Perm> {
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
struct Input<'a> {
    s: &'a Space,
    ix: AeSym,
    t: Tables,
    d: Table2,
    inv: Vec<Perm>,
    swap: Vec<usize>,
    db: Vec<Vec<bool>>,
    fast: Option<transport::Transport>,
    partial: Option<partial::Partial>,
    lazy: bool,
}
pub(super) fn paths(
    ix: &AeSym,
    d: &Table2,
    c: Cube,
    n: usize,
    w: &mut Vec<usize>,
    out: &mut Vec<(Cube, Vec<usize>)>,
) {
    visit(ix, d, c, n, w, &mut |z, path| {
        out.push((z, path.to_vec()));
        true
    });
}

// A visitor can terminate a descent as soon as all 960 corners have
// witnesses. Returning false only discards further candidate words.
fn visit(
    ix: &AeSym,
    d: &Table2,
    c: Cube,
    n: usize,
    w: &mut Vec<usize>,
    next: &mut impl FnMut(Cube, &[usize]) -> bool,
) -> bool {
    if n == 0 {
        return next(c, w);
    }
    let x = Coords::of(&c);
    for m in 0..16 {
        let y = move_tables().apply(&x, m);
        if d.get(ix.index(&y)) as usize == (n - 1) % 3 {
            w.push(m);
            let more = visit(ix, d, c.apply(m), n - 1, w, next);
            w.pop();
            if !more {
                return false;
            }
        }
    }
    true
}
impl Input<'_> {
    fn collect(
        &self,
        x: Cube,
        b: bool,
        solved: &mut [Vec<bool>],
        live: &mut [u64; 15],
        endpoints: &mut Vec<partial::Endpoint>,
    ) -> usize {
        let y = if b { x.conjugate(&SWAP_AB).unwrap() } else { x };
        let i = self.ix.index(&Coords::of(&y));
        // These files are generated only for positions at depth >=10
        // on each side. A residue alone is not a depth check.
        if self.d.get(i) == 2 {
            assert!([4121835715, 4124943795, 4127405819].contains(&i));
            return 0;
        }
        assert_eq!(self.d.get(i), 1);
        if self.lazy && *live == [0; 15] {
            return 0;
        }
        let mut unique = HashSet::new();
        visit(&self.ix, &self.d, y, 10, &mut vec![], &mut |z, w| {
            assert_eq!(w.len(), 10);
            assert_eq!(z, y.apply_seq(w));
            if !unique.insert(z) || (self.fast.is_some() && *live == [0; 15]) {
                return true;
            }
            let cfg = self.s.id(&z).unwrap();
            let q = self.s.pat.of_cfg[cfg as usize] as usize;
            let r = self.s.rot[cfg as usize] as usize;
            let mut padded = [0; 16];
            padded[..12].copy_from_slice(&z.xb);
            let xb: Perm = self.s.pattern_xb(cfg, &padded)[..12].try_into().unwrap();
            if let Some(fast) = &self.fast {
                let c = corners().id(&z) as usize;
                let pc0 = self.s.corners.of_fixed[r * 960 + c] as usize;
                if self.partial.is_some() {
                    endpoints.push(partial::Endpoint {
                        q,
                        xb,
                        pc0,
                        swapped: b,
                    });
                }
                fast.intersect(
                    q,
                    self.t.rank[pack(xb)] as usize,
                    pc0,
                    b.then_some(&self.swap[..]),
                    live,
                );
                return !self.lazy || *live != [0; 15];
            }
            let (shape, ways) = &self.t.norm[q];
            for a in 0..960 {
                if solved.iter().all(|row| row[a]) {
                    continue;
                }
                let mut c = if b { self.swap[a] } else { a };
                for &m in w {
                    c = move_tables().c[c][m] as usize;
                }
                let pc = self.s.corners.of_fixed[r * 960 + c] as usize;
                let rank = self.t.rank[pack(perm(xb, self.inv[pc]))] as usize;
                for (row, db) in solved.iter_mut().zip(&self.db) {
                    row[a] |= ways
                        .iter()
                        .any(|&(k, _)| db[shape * N_MSET + self.t.sym_b[k][rank] as usize]);
                }
            }
            true
        });
        assert!(!unique.is_empty());
        unique.len()
    }
}

pub fn run() {
    let mut args: Vec<_> = std::env::args().collect();
    let output = if args.get(2).map(String::as_str) == Some("--left") {
        args.remove(2);
        Some(args.remove(2))
    } else {
        None
    };
    let mut survivors = std::collections::BTreeSet::new();
    assert!(
        args.len() >= 4,
        "anchors --transfer|--transport|--partial|--lazy|--spatial [--left OUT.txt] BASES.txt counts.bin [...]"
    );
    let spatial = args[1] == "--spatial";
    let lazy = spatial || args[1] == "--lazy";
    let wants_partial = lazy || args[1] == "--partial";
    let uses_transport = wants_partial || args[1] == "--transport";
    assert!(
        !uses_transport || args.len() == 4,
        "--transport and --partial require a single counts file"
    );
    let s = space();
    let t = Tables::new(s);
    let ix = AeSym::new(true);
    let d = Table2::load(Path::new("phase1.bin"), ix.size()).unwrap();
    let swap: Vec<_> = corners()
        .id_to_state
        .iter()
        .map(|&(cp, co)| {
            let x = Cube {
                cp,
                co,
                ..Cube::solved()
            }
            .conjugate(&SWAP_AB)
            .unwrap();
            corners().id(&x) as usize
        })
        .collect();
    assert_eq!(swap.iter().collect::<HashSet<_>>().len(), 960);
    let mut partial = None;
    let db: Vec<Vec<bool>> = args[3..]
        .iter()
        .map(|file| {
            let data = fs::read(file).unwrap();
            assert_eq!(data.len(), 27 * N_MSET * 16);
            let mut missing = 0u64;
            let full = data
                .chunks_exact(16)
                .enumerate()
                .map(|(i, v)| {
                    let n = u32::from_le_bytes(v[..4].try_into().unwrap());
                    assert!(n <= N_H as u32);
                    missing += t.orbits[i / N_MSET].weight * n as u64;
                    n == 0
                })
                .collect();
            println!("{file} T residual {missing}");
            if wants_partial {
                partial = Some(partial::Partial::load(s, file, &data));
            }
            full
        })
        .collect();
    let inv = corner_inverse(s);
    let fast = uses_transport.then(|| transport::Transport::new(s, &t, &inv, &db[0]));
    let x = Input {
        s,
        t,
        ix,
        d,
        inv,
        fast,
        partial,
        lazy,
        swap,
        db,
    };
    if spatial {
        return spatial::run(&x, &args[2], output);
    }
    let mut prior = 0;
    let mut covered = vec![0u64; x.db.len()];
    let mut all = vec![0; x.db.len()];
    let mut eligible = 0;
    let mut words = 0;
    let mut partial_candidates = 0;
    let mut partial_covered = 0;
    let mut seen = HashSet::new();
    let started = Instant::now();
    for line in fs::read_to_string(&args[2]).unwrap().lines() {
        let raw: [u8; 72] = line
            .bytes()
            .map(|c| c - b'0')
            .collect::<Vec<_>>()
            .try_into()
            .unwrap();
        let c = Cube::from_stickers(&raw).unwrap();
        assert_eq!((c.cp, c.co), (Cube::solved().cp, Cube::solved().co));
        assert!(seen.insert(c));
        if lazy && seen.len() % 32768 == 0 {
            eprintln!(
                "bases {} elapsed {:.1}s survivors {}",
                seen.len(),
                started.elapsed().as_secs_f64(),
                survivors.len()
            );
        }
        let mut ok = vec![vec![false; 960]; x.db.len()];
        let mut live = [u64::MAX; 15];
        let mut endpoints = vec![];
        let n = x.collect(c, false, &mut ok, &mut live, &mut endpoints)
            + x.collect(c, true, &mut ok, &mut live, &mut endpoints);
        if n == 0 {
            prior += 960;
            continue;
        }
        if let Some(partial) = &x.partial {
            let candidates: u64 = live.iter().map(|bits| u64::from(bits.count_ones())).sum();
            partial.check(&x, &endpoints, &mut live);
            let remaining: u64 = live.iter().map(|bits| u64::from(bits.count_ones())).sum();
            partial_candidates += candidates;
            partial_covered += candidates - remaining;
        }
        if x.fast.is_some() {
            for (a, covered) in ok[0].iter_mut().enumerate() {
                *covered = live[a / 64] >> (a % 64) & 1 == 0;
            }
        }
        words += n;
        eligible += 960;
        if output.is_some() {
            for (a, &(cp, co)) in corners().id_to_state.iter().enumerate() {
                if ok.iter().all(|r| !r[a]) {
                    let y = Cube { cp, co, ..c };
                    assert!(survivors.insert(y.to_stickers()));
                }
            }
        }
        for (i, row) in ok.into_iter().enumerate() {
            let count = row.into_iter().filter(|&x| x).count();
            covered[i] += count as u64;
            all[i] += u64::from(count == 960);
        }
    }
    assert_eq!(prior, 138240);
    let label = if lazy {
        "visited_side_endpoints"
    } else {
        "distinct_side_endpoints"
    };
    println!(
        "bases {} prior {prior} eligible {eligible} {label} {words}",
        seen.len()
    );
    for (i, file) in args[3..].iter().enumerate() {
        println!(
            "{file} covered {} whole_bases {} left {}",
            covered[i],
            all[i],
            eligible - covered[i]
        );
    }
    if x.partial.is_some() {
        println!("partial candidates {partial_candidates} additional covered {partial_covered}");
    }
    if let Some(dest) = output {
        use std::io::Write;
        let mut f = std::io::BufWriter::new(fs::File::create(dest).unwrap());
        println!("union left {}", survivors.len());
        for s in survivors {
            f.write_all(&s.map(|i| i + b'0')).unwrap();
            f.write_all(b"\n").unwrap();
        }
        f.flush().unwrap();
    }
}

#[path = "uniform_finish.rs"]
pub(super) mod uniform_finish;

#[path = "point_replay.rs"]
pub(super) mod point_replay;

#[path = "probe31.rs"]
pub(super) mod probe31;

#[path = "repair_replay.rs"]
pub(super) mod repair_replay;
