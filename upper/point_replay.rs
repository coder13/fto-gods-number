// Run in data/upper. The counts and .partial file guide the choice of
// entrance only. Each printed solution is checked on the original stickers.
use super::*;
use omelettehedron::{
    chen::{p2bfs::solve::Views, tables::P2},
    cube::{conjugate_move, SWAP_AB},
    geometry::{rotation_group, transpose},
    notation::{apply_physical, format_moves, is_solved_physical, solution_to_physical, Frame},
};
use std::collections::BTreeMap;
use std::io::{self, BufRead, BufReader, BufWriter, Read, Write};

const KEYS: usize = 27 * N_MSET;

struct Request {
    key: usize,
    target: usize,
    sym: usize,
    raw: String,
    path: Vec<usize>,
    other: bool,
}

fn requests(
    s: &Space,
    t: &Tables,
    inv: &[Perm],
    views: &Views,
    counts: &str,
    files: &[String],
    extra: Option<&str>,
) -> Vec<Request> {
    let mut entrances = HashMap::new();
    if let Some(file) = extra {
        for line in BufReader::new(fs::File::open(file).unwrap()).lines() {
            let line = line.unwrap();
            let fields: Vec<_> = line.split_whitespace().collect();
            let d: usize = fields[4].parse().unwrap();
            assert!(d <= 9 && fields.len() == 5 + d);
            let path: Vec<_> = fields[5..]
                .iter()
                .map(|m| {
                    let m: usize = m.parse().unwrap();
                    assert!(m < 16);
                    conjugate_move(m, &SWAP_AB)
                })
                .collect();
            assert!(entrances.insert(fields[1].to_string(), path).is_none());
        }
    }
    let bytes = fs::read(counts).unwrap();
    assert_eq!(bytes.len(), KEYS * 16);
    let full: Vec<_> = bytes
        .chunks_exact(16)
        .map(|row| row[..4] == [0; 4])
        .collect();
    let partial = partial::Partial::load(s, counts, &bytes);
    drop(bytes);
    let ix = AeSym::new(true);
    let d = Table2::load(Path::new("phase1.bin"), ix.size()).unwrap();
    assert_eq!(d.hist.len(), 12);
    let mut result = vec![];
    for file in files {
        for line in BufReader::new(fs::File::open(file).unwrap()).lines() {
            let line = line.unwrap();
            let (slot, raw) = line.split_once(' ').unwrap();
            let slot: usize = slot.parse().unwrap();
            let stickers: [u8; 72] = raw.as_bytes().try_into().unwrap();
            assert!(stickers.iter().all(|b| (b'0'..=b'7').contains(b)));
            let stickers = stickers.map(|b| b - b'0');
            let x = Cube::from_stickers(&stickers).unwrap();
            assert_eq!(x.to_stickers(), stickers);
            assert_eq!((x.cp[0], x.co[0]), (0, 0));
            assert_eq!(ix.index(&Coords::of(&x)), slot);
            assert_eq!(d.get(slot), 1);
            let mut add = |z: Cube, w: &[usize], other: bool| {
                let p = views.of_p2(&P2::of(&z).unwrap());
                let rank =
                    t.rank[pack(perm(p.xb[..12].try_into().unwrap(), inv[p.pc as usize]))] as usize;
                let (shape, ways) = &t.norm[p.q as usize];
                for &(sym, e) in ways {
                    let key = shape * N_MSET + t.sym_b[sym][rank] as usize;
                    let c = s.corners.sym[p.pc as usize][sym] as usize;
                    if other || full[key] || partial.covers(key, c, e as usize) {
                        result.push(Request {
                            key,
                            target: c * N_E + e as usize,
                            sym,
                            raw: raw.into(),
                            path: w.to_vec(),
                            other,
                        });
                        if !other {
                            return false;
                        }
                    }
                }
                true
            };
            let exhausted = visit(&ix, &d, x, 10, &mut vec![], &mut |z, w| add(z, w, false));
            assert!(!exhausted, "uncovered start {line}");
            if let Some(w) = entrances.remove(raw) {
                let z = x.conjugate(&SWAP_AB).unwrap().apply_seq(&w);
                add(z, &w, true);
            }
        }
    }
    assert!(
        entrances.is_empty(),
        "extra entrance has no matching original"
    );
    result.sort_unstable_by_key(|r| r.key);
    result
}

// The saved word is in its original orientation. Recover a normalizing
// symmetry that realizes the complete recorded key and shift, including
// the B labels when more than one symmetry sends the pattern to its root.
pub(super) fn normalized(
    s: &Space,
    t: &Tables,
    inv: &[Perm],
    exact: &excursions::Exact,
    key: usize,
    score: u32,
    word: u64,
) -> Vec<usize> {
    let depth = score >> 20;
    assert!(depth == 16 || word >> (4 * depth) == 0);
    let mut prefix: Vec<_> = (0..depth)
        .rev()
        .map(|i| ((word >> (4 * i)) & 15) as usize)
        .collect();
    let q = exact.endpoint(s, &prefix);
    let (shape, ways) = &t.norm[q];
    assert_eq!(*shape, key / N_MSET);
    let mut c = 0;
    let mut b = Cube::solved().xb;
    for &m in &prefix {
        c = s.corners.next[c][m] as usize;
        b = perm(b, s.pat.xb_src[m]);
    }
    let rank = t.rank[pack(perm(b, inv[c]))] as usize;
    let h = (score & 0xfffff) as usize;
    let &(k, _) = ways
        .iter()
        .find(|&&(k, e)| {
            e as usize == h / N_C
                && s.corners.sym[c][k] as usize == h % N_C
                && t.sym_b[k][rank] as usize == key % N_MSET
        })
        .expect("no matching ORW1 symmetry");
    for m in &mut prefix {
        *m = t.rename[k][*m];
    }
    prefix
}

pub(crate) fn run() {
    let mut args = std::env::args().skip(2).peekable();
    let test = args.peek().map(String::as_str) == Some("--test");
    if test {
        args.next();
    }
    let extra = if args.peek().map(String::as_str) == Some("--either") {
        args.next();
        Some(args.next().expect("missing .shallow file"))
    } else {
        None
    };
    let args: Vec<_> = args.collect();
    assert!(
        args.len() >= 3,
        "anchors --point-replay [--test] [--either FILE.shallow] COUNTS TRACE|- FILE.starts ..."
    );
    let s = space();
    let t = Tables::new(s);
    let inv = corner_inverse(s);
    let views = Views::new();
    let req = requests(s, &t, &inv, &views, &args[0], &args[2..], extra.as_deref());
    eprintln!("{} requests prepared", req.len());
    let g = Group::new(s);
    let rel = Relative::new(s);
    let exact = excursions::Exact::new(s);
    let rotations = rotation_group();
    let input: Box<dyn Read> = if args[1] == "-" {
        Box::new(io::stdin().lock())
    } else {
        Box::new(fs::File::open(&args[1]).unwrap())
    };
    let mut stream = BufReader::with_capacity(1 << 20, input);
    let mut out = BufWriter::new(io::stdout().lock());
    let mut header = [0; 16];
    stream.read_exact(&mut header).unwrap();
    let le = |x: &[u8]| u32::from_le_bytes(x.try_into().unwrap());
    assert_eq!(&header[..4], b"ORW1");
    assert_eq!(le(&header[4..8]), KEYS as u32);
    assert_eq!(le(&header[8..12]), 96);
    let top = le(&header[12..]);
    assert!(top == 16 || (test && (12..=15).contains(&top)));
    let mut row = [0; 96 * 12];
    let mut i = 0;
    let starts = req.iter().filter(|r| !r.other).count();
    let mut best = BTreeMap::new();
    let mut fixed = BTreeMap::new();
    for key in 0..KEYS {
        let mut size = [0; 4];
        stream.read_exact(&mut size).unwrap();
        let n = le(&size) as usize;
        assert!(n <= 96);
        stream.read_exact(&mut row[..n * 12]).unwrap();
        while i < req.len() && req[i].key == key {
            let r = &req[i];
            i += 1;
            let witness = row[..n * 12]
                .chunks_exact(12)
                .filter_map(|entry| {
                    let score = le(&entry[..4]);
                    let h = (score & 0xfffff) as usize;
                    assert!(score >> 20 <= top && h < N_H);
                    let delta = rel.delta(&g, (h % N_C) * N_E + h / N_C, r.target);
                    (r.path.len() + (score >> 20) as usize + g.dist[delta] as usize <= 32).then(
                        || {
                            (
                                score,
                                u64::from_le_bytes(entry[4..].try_into().unwrap()),
                                delta,
                            )
                        },
                    )
                })
                .min_by_key(|&(score, _, delta)| ((score >> 20) + g.dist[delta] as u32, score));
            let Some((score, word, delta)) = witness else {
                assert!(
                    test || r.other,
                    "missing witness for key {key} start {}",
                    r.raw
                );
                continue;
            };
            let cost = r.path.len() + (score >> 20) as usize + g.dist[delta] as usize;
            if !r.other {
                assert!(fixed.insert(&r.raw, cost).is_none());
            }
            let candidate = (cost, r.other, score, word, delta, i - 1);
            let b = best.entry(&r.raw).or_insert(candidate);
            *b = (*b).min(candidate);
        }
    }
    assert_eq!(stream.read(&mut [0]).unwrap(), 0);
    assert_eq!(i, req.len());
    assert!(test || (fixed.len() == starts && best.len() == starts));
    let mut splits = BTreeMap::new();
    let mut totals = BTreeMap::new();
    let mut saved = 0;
    for (&raw_start, &(cost, other, score, word, delta, index)) in &best {
        let r = &req[index];
        let key = r.key;
        assert_eq!(raw_start, &r.raw);
        let mut prefix = normalized(s, &t, &inv, &exact, key, score, word);
        prefix.extend(recover::suffix(s, &g, delta));
        let back: Vec<_> = prefix
            .iter()
            .rev()
            .map(|m| t.rename[r.sym].iter().position(|n| n == m).unwrap() ^ 1)
            .collect();
        let raw: [u8; 72] = r.raw.as_bytes().try_into().unwrap();
        let raw = raw.map(|b| b - b'0');
        let x = Cube::from_stickers(&raw).unwrap();
        let y = if other {
            x.conjugate(&SWAP_AB).unwrap()
        } else {
            x
        };
        let mut w = r.path.to_vec();
        w.extend(recover::fixed_end(
            &views,
            &rotations,
            y.apply_seq(&r.path),
            &back,
        ));
        assert_eq!(cost, w.len());
        if other {
            for m in &mut w {
                *m = conjugate_move(*m, &transpose(&SWAP_AB));
            }
        }
        assert_eq!(x.apply_seq(&w), Cube::solved());
        let physical = solution_to_physical(Frame::identity(), &w, false);
        assert!(physical.len() <= 32 && is_solved_physical(&apply_physical(&raw, &physical)));
        writeln!(out, "{}\t{}", r.raw, format_moves(&physical)).unwrap();
        *splits
            .entry((other, r.path.len(), g.dist[delta], score >> 20))
            .or_insert(0usize) += 1;
        *totals.entry(cost).or_insert(0usize) += 1;
        if let Some(&first) = fixed.get(raw_start) {
            saved += first - cost;
        }
    }
    out.flush().unwrap();
    for ((other, d, mid, last), n) in splits {
        eprintln!(
            "side {} entrance {d} subgroup {mid} reference {last} count {n}",
            if other { "B" } else { "A" }
        );
    }
    eprintln!(
        "lengths {totals:?} saved {saved} against {} fixed entrances",
        fixed.len()
    );
    eprintln!("ORW1 depth {top} solved {}/{starts}", best.len());
}
