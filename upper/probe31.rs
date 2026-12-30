// Sample uniform legal positions outside the 8+23 shortcut. Replay an
// actual word on all 72 stickers for every reported success. Failure
// only means this particular database / entrance policy had no witness.
use super::*;
use omelettehedron::{
    bench::random_positions,
    chen::{p2bfs::solve::Views, tables::P2},
    cube::conjugate_move,
    geometry::{rotation_group, transpose, Mat},
    notation::{apply_physical, format_moves, is_solved_physical, solution_to_physical, Frame},
};
use std::{
    collections::BTreeMap,
    io::{self, BufWriter, Write},
};

fn le(v: &[u8]) -> usize {
    u32::from_le_bytes(v[..4].try_into().unwrap()) as usize
}

struct Search<'a> {
    s: &'a Space,
    ix: AeSym,
    ranks: Vec<u8>,
    t: Tables,
    inv: Vec<Perm>,
    g: Group,
    rel: Relative,
    views: Views,
    exact: excursions::Exact,
    rotations: Vec<Mat>,
    data: Vec<u8>,
    offsets: Vec<u32>,
}

impl Search<'_> {
    fn rank(&self, co: &Coords) -> u8 {
        let k = self.ix.index(co);
        (self.ranks[k / 2] >> (4 * (k % 2))) & 15
    }

    fn finish(&self, z: Cube, budget: usize) -> Option<Vec<usize>> {
        let p = self.views.of_p2(&P2::of(&z).unwrap());
        let rank = self.t.rank[pack(perm(
            p.xb[..12].try_into().unwrap(),
            self.inv[p.pc as usize],
        ))] as usize;
        let (shape, ways) = &self.t.norm[p.q as usize];
        for &(sym, e) in ways {
            let key = shape * N_MSET + self.t.sym_b[sym][rank] as usize;
            let start = self.offsets[key] as usize;
            let c = self.s.corners.sym[p.pc as usize][sym] as usize;
            for entry in self.data[start + 4..self.offsets[key + 1] as usize].chunks_exact(12) {
                let score = le(entry);
                let h = score & 0xfffff;
                assert!(h < N_H && score >> 20 <= 16);
                let delta =
                    self.rel
                        .delta(&self.g, (h % N_C) * N_E + h / N_C, c * N_E + e as usize);
                if (score >> 20) + self.g.dist[delta] as usize > budget {
                    continue;
                }
                let code = u64::from_le_bytes(entry[4..].try_into().unwrap());
                let mut prefix = point_replay::normalized(
                    self.s,
                    &self.t,
                    &self.inv,
                    &self.exact,
                    key,
                    score as u32,
                    code,
                );
                prefix.extend(recover::suffix(self.s, &self.g, delta));
                let back: Vec<_> = prefix
                    .iter()
                    .rev()
                    .map(|m| self.t.rename[sym].iter().position(|n| n == m).unwrap() ^ 1)
                    .collect();
                let w = recover::fixed_end(&self.views, &self.rotations, z, &back);
                assert!(w.len() <= budget && z.apply_seq(&w) == Cube::solved());
                return Some(w);
            }
        }
        None
    }

    fn search(&self, x: Cube, left: u8, cost: usize, tried: &mut usize) -> Option<Vec<usize>> {
        if left == 0 {
            *tried += 1;
            return self.finish(x, 31 - cost);
        }
        let c = Coords::of(&x);
        for m in 0..16 {
            if self.rank(&move_tables().apply(&c, m)) < left {
                if let Some(mut w) = self.search(x.apply(m), left - 1, cost, tried) {
                    w.insert(0, m);
                    return Some(w);
                }
            }
        }
        None
    }
}

pub(crate) fn run() {
    let args: Vec<_> = std::env::args().collect();
    assert_eq!(
        args.len(),
        5,
        "anchors --probe31 words.bin (draws seed | --file INPUT | --all-file INPUT)"
    );
    // Also produce physical solutions for the cases normally omitted by
    // the 8+23 shortcut. Preserve the original random and --file pilots.
    let all = args[3] == "--all-file";
    let (sample, source) = if all || args[3] == "--file" {
        let mut seen = HashSet::new();
        let rows = fs::read_to_string(&args[4])
            .unwrap()
            .lines()
            .map(|line| {
                let raw: [u8; 72] = line
                    .split_whitespace()
                    .next()
                    .unwrap()
                    .as_bytes()
                    .try_into()
                    .unwrap();
                assert!(raw.iter().all(|b| (b'0'..=b'7').contains(b)) && seen.insert(raw));
                let stickers = raw.map(|v| v - b'0');
                let x = Cube::from_stickers(&stickers).unwrap();
                assert_eq!(x.to_stickers(), stickers);
                x
            })
            .collect::<Vec<_>>();
        (rows, String::from(if all { "all-file" } else { "file" }))
    } else {
        let draws: usize = args[3].parse().unwrap();
        let seed: u64 = args[4].parse().unwrap();
        (random_positions(draws, seed), format!("seed {seed}"))
    };
    let draws = sample.len();
    assert!(draws > 0);
    let data = fs::read(&args[2]).unwrap();
    assert_eq!(&data[..4], b"ORW1");
    assert_eq!(
        (le(&data[4..]), le(&data[8..]), le(&data[12..])),
        (27 * N_MSET, 96, 16)
    );
    let mut offsets = vec![16u32];
    for _ in 0..27 * N_MSET {
        let start = *offsets.last().unwrap() as usize;
        let n = le(&data[start..]);
        assert!(n <= 96);
        offsets.push(u32::try_from(start + 4 + 12 * n).unwrap());
    }
    assert_eq!(data.len(), *offsets.last().unwrap() as usize);
    let s = space();
    let a = Search {
        s,
        ix: AeSym::new(true),
        ranks: fs::read("ranks.bin").unwrap(),
        t: Tables::new(s),
        inv: corner_inverse(s),
        g: Group::new(s),
        rel: Relative::new(s),
        views: Views::new(),
        exact: excursions::Exact::new(s),
        rotations: rotation_group(),
        data,
        offsets,
    };
    assert_eq!(2 * a.ranks.len(), a.ix.size());
    let mut out = BufWriter::new(io::stdout().lock());
    let mut results = BTreeMap::new();
    let mut lengths = BTreeMap::new();
    let mut ranks = BTreeMap::new();
    let mut outside = 0usize;
    let mut solved = 0usize;
    let mut tested = 0usize;
    let mut examples = 0usize;
    for x in sample {
        let r = a.rank(&Coords::of(&x));
        if !all && r < 9 {
            continue;
        }
        let y = x.conjugate(&SWAP_AB).unwrap();
        let q = a.rank(&Coords::of(&y));
        if !all && q < 9 {
            continue;
        }
        assert!(r <= 11 && q <= 11);
        outside += 1;
        let kind = (r.min(q), r.max(q));
        *ranks.entry(kind).or_insert(0usize) += 1;
        let raw = x.to_stickers();
        let label = String::from_utf8(raw.map(|b| b + b'0').to_vec()).unwrap();
        let mut hit = false;
        'attempt: for d in 9.min(r).min(q)..=11 {
            for (side, z, k) in [(0, x, r), (1, y, q)] {
                if k > d {
                    continue;
                }
                let mut tried = 0;
                let word = a.search(z, d, d as usize, &mut tried);
                tested += tried;
                assert!(tried > 0 || k < d);
                if let Some(mut w) = word {
                    if side == 1 {
                        for m in &mut w {
                            *m = conjugate_move(*m, &transpose(&SWAP_AB));
                        }
                    }
                    assert_eq!(x.apply_seq(&w), Cube::solved());
                    let physical = solution_to_physical(Frame::identity(), &w, false);
                    assert!(
                        physical.len() <= 31
                            && is_solved_physical(&apply_physical(&raw, &physical))
                    );
                    writeln!(out, "{label}\t{}", format_moves(&physical)).unwrap();
                    *lengths.entry(physical.len()).or_insert(0usize) += 1;
                    let stage = if side == 1 && r <= d {
                        "other side"
                    } else if tried == 1 {
                        "first"
                    } else {
                        "alternate"
                    };
                    *results.entry((kind, d, stage)).or_insert(0usize) += 1;
                    hit = true;
                    solved += 1;
                    break 'attempt;
                }
            }
            if d == 9 && examples < 8 {
                eprintln!("no 9+22 ranks {r} {q} {label}");
                examples += 1;
            }
        }
        if !hit {
            eprintln!("uncovered {r} {q} {label}");
        }
    }
    out.flush().unwrap();
    eprintln!("draws {draws} {source} outside {outside} ranks {ranks:?}");
    for ((k, d, stage), n) in results {
        eprintln!("ranks {k:?} entrance {d} {stage} solved {n}");
    }
    eprintln!("tested {tested} endpoints, solved {solved}/{outside} lengths {lengths:?}");
}
