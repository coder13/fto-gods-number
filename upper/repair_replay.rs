// Independently recover complete physical solutions for the sparse repair
// pass. The GPU provides only a proposed detour. No GPU distance, group
// lookup or reported destination is trusted in the sticker check.
use super::*;
use omelettehedron::{
    chen::p2bfs::solve::{phys_move, PState},
    notation::{apply_physical, format_moves, is_solved_physical},
};
use rayon::prelude::*;
use std::collections::BTreeSet;
use std::io::{self, BufReader, Read, Write};

type Key = (usize, usize, u32);

#[path = "fmc31/search.rs"]
pub(crate) mod fmc31;

fn le(a: &[u8]) -> usize {
    u32::from_le_bytes(a[..4].try_into().unwrap()) as usize
}

fn frontier(path: &str) -> ([usize; 5], BTreeSet<Key>) {
    let data = fs::read(path).unwrap();
    let header = std::array::from_fn(|i| le(&data[i * 4..]));
    let n = le(&data[20..]);
    assert_eq!(data.len(), 24 + 8 * 81 + 8 * n);
    assert!(
        header[0] == 0x31465242
            && header[1] < 27
            && header[2] < header[3]
            && header[3] <= N_MSET
            && matches!(header[4], 21 | 22)
    );
    let mut left = BTreeSet::new();
    let mut groups = BTreeSet::new();
    let mut pairs = data[24..].chunks_exact(8);
    for _ in 0..81 {
        let group = pairs.next().unwrap();
        let q = le(group);
        assert!(q < N_Q && groups.insert(q));
        for _ in 0..le(&group[4..]) {
            let row = pairs.next().unwrap();
            let (b, c) = (le(row), le(&row[4..]));
            assert!(b < (1 << 24) && c < N_C && left.insert((q, c, b as u32)));
        }
    }
    assert_eq!(left.len(), n);
    (header, left)
}

fn start(key: Key, inv: &[Perm]) -> PState {
    let (q, c, b) = key;
    let colours: Perm = std::array::from_fn(|j| ((b >> (2 * j)) & 3) as u8);
    for k in 0..4 {
        assert_eq!(colours.iter().filter(|&&x| x == k).count(), 3);
    }
    let mut xb = [0; 16];
    xb[..12].copy_from_slice(&perm(colours, inverse(inv[c])));
    PState {
        q: q as u16,
        pc: c as u16,
        xb,
    }
}

pub(crate) fn run() {
    let args: Vec<_> = std::env::args().collect();
    let sparse = args[1] == "--rare-replay";
    if sparse {
        assert_eq!(args.len(), 4, "anchors --rare-replay words.bin rows.txt");
    } else {
        assert!(matches!(args.len(),6|7),"anchors --repair-replay words.bin initial.brf final.brf detours.txt [extra-anchor.txt] OR paths.bin --ordered");
    }
    let ordered = args.get(6).is_some_and(|v| v == "--ordered");
    // Check the ordered survivor subsequence without two large trees.
    let mut pending_file = ordered.then(|| BufReader::new(fs::File::open(&args[4]).unwrap()));
    let mut pending_count = 0;
    let (hdr, rest) = if let Some(reader) = &mut pending_file {
        let mut head = [0u8; 24];
        reader.read_exact(&mut head).unwrap();
        let header: [usize; 5] = std::array::from_fn(|j| le(&head[j*4..]));
        assert!(header[0] == 0x31465242 && header[1] < 27 &&
                header[2] < header[3] && header[3] <= N_MSET && matches!(header[4], 21 | 22));
        pending_count = le(&head[20..]);
        (header, BTreeSet::new())
    } else if sparse {
        ([0x31465242, 0, 0, N_MSET, 22], BTreeSet::new())
    } else {
        frontier(&args[4])
    };
    let s = space();
    let inv = corner_inverse(s);
    let t = Tables::new(s);
    let g = Group::new(s);
    let rel = Relative::new(s);
    let exact = excursions::Exact::new(s);
    let data = fs::read(&args[2]).unwrap();
    assert_eq!(&data[..4], b"ORW1");
    assert_eq!(
        (le(&data[4..]), le(&data[8..]), le(&data[12..])),
        (27 * N_MSET, 96, 16)
    );
    let mut offsets = vec![16usize];
    for _ in 0..27 * N_MSET {
        let i = *offsets.last().unwrap();
        let k = le(&data[i..]);
        assert!(k <= 96);
        offsets.push(i + 4 + 12 * k);
    }
    assert_eq!(data.len(), *offsets.last().unwrap());
    // Construct the 16 exact 72-sticker pullbacks independently of the
    // CUDA tables. Reuse their action for the large early pass.
    let solved = Cube::solved().to_stickers();
    let turns: [[u8; 72]; 16] =
        std::array::from_fn(|m| apply_physical(&std::array::from_fn(|j| j as u8), &[phys_move(m)]));
    let play = |mut stickers: [u8; 72], path: &[usize]| {
        for &m in path {
            stickers = turns[m].map(|p| stickers[p as usize]);
        }
        stickers
    };
    let replay = |key: Key, d: u64, code: u64, extra: Option<(usize, [u8; 12])>| {
        if !sparse {
            assert_eq!(t.norm[key.0].0, hdr[1]);
        }
        assert!((hdr[2]..hdr[3]).contains(&(t.rank[key.2 as usize] as usize)));
        let p = start(key, &inv);
        let raw = p.cube().to_stickers();
        let mut moves: Vec<_> = (0..d).map(|i| ((code >> (4 * i)) & 15) as usize).collect();
        let middle = play(raw, &moves);
        let mut y = p;
        y.q = (code >> 48) as u16;
        assert!((y.q as usize) < N_Q);
        for i in 0..d {
            let m = ((code >> (4 * i)) & 15) as usize;
            y.pc = s.corners.next[y.pc as usize][m];
            let x = perm(y.xb[..12].try_into().unwrap(), s.pat.xb_src[m]);
            y.xb[..12].copy_from_slice(&x);
        }
        assert_eq!(
            middle,
            y.cube().to_stickers(),
            "incorrect detour destination"
        );
        let rank = t.rank[pack(perm(y.xb[..12].try_into().unwrap(), inv[y.pc as usize]))] as usize;
        let (shape, ways) = &t.norm[y.q as usize];
        'finish: for &(sym, e) in ways {
            let k = shape * N_MSET + t.sym_b[sym][rank] as usize;
            let c = s.corners.sym[y.pc as usize][sym] as usize;
            let more = extra
                .iter()
                .filter(|(key, _)| *key == k)
                .map(|(_, entry)| entry.as_slice());
            for entry in data[offsets[k] + 4..offsets[k + 1]]
                .chunks_exact(12)
                .chain(more)
            {
                let score = le(entry);
                let h = score & 0xfffff;
                assert!(h < N_H && score >> 20 <= 16);
                let delta = rel.delta(&g, (h % N_C) * N_E + h / N_C, c * N_E + e as usize);
                if moves.len() + (score >> 20) + g.dist[delta] as usize > hdr[4] {
                    continue;
                }
                let w = u64::from_le_bytes(entry[4..].try_into().unwrap());
                let mut from = point_replay::normalized(s, &t, &inv, &exact, k, score as u32, w);
                from.extend(recover::suffix(s, &g, delta));
                moves.extend(
                    from.iter()
                        .rev()
                        .map(|m| t.rename[sym].iter().position(|n| n == m).unwrap() ^ 1),
                );
                break 'finish;
            }
        }
        assert!(moves.len() <= hdr[4]);
        let end = play(middle, &moves[d as usize..]);
        assert!(end == solved || is_solved_physical(&end));
        (raw, moves)
    };
    if sparse {
        // Individual sticker witnesses only. Mixed shapes may require a
        // different additional anchor after each initial detour. Unlike
        // ordered mode, no claim about frontier completeness is made.
        let mut seen = BTreeSet::new();
        for line in fs::read_to_string(&args[3]).unwrap().lines() {
            let xs: Vec<u64> = line.split_whitespace().map(|v| v.parse().unwrap()).collect();
            assert!(matches!(xs.len(), 3 | 5 | 8));
            let (q, c, b) = (xs[0], xs[1], xs[2]);
            assert!(q < N_Q as u64 && c < N_C as u64 && b < (1 << 24));
            let key = (q as usize, c as usize, b as u32);
            assert!(seen.insert(key));
            let raw = start(key, &inv).cube().to_stickers();
            let digits = String::from_utf8(raw.map(|x| x + b'0').to_vec()).unwrap();
            if xs.len() == 3 {
                println!("{digits} 1");
                continue;
            }
            let (d, code) = (xs[3], xs[4]);
            assert!(d <= 12 && ((code & ((1u64 << 48) - 1)) >> (4 * d)) == 0);
            let extra = if xs.len() == 8 {
                let (k, score, w) = (xs[5], xs[6], xs[7]);
                assert!(k < (27 * N_MSET) as u64 && score >> 20 <= 16);
                let mut entry = [0; 12];
                entry[..4].copy_from_slice(&(score as u32).to_le_bytes());
                entry[4..].copy_from_slice(&w.to_le_bytes());
                Some((k as usize, entry))
            } else {
                None
            };
            let (actual, indices) = replay(key, d, code, extra);
            let moves: Vec<_> = indices.into_iter().map(phys_move).collect();
            assert_eq!(raw, actual);
            assert!(moves.len() <= 22 && is_solved_physical(&apply_physical(&raw, &moves)));
            println!("{digits}\t{}", format_moves(&moves));
        }
        assert!(!seen.is_empty());
        return;
    }
    if ordered {
        assert_eq!(args.len(), 7);
        let initial = fs::read(&args[3]).unwrap();
        let paths = fs::read(&args[5]).unwrap();
        assert_eq!(hdr, std::array::from_fn(|j| le(&initial[4 * j..])));
        let n = le(&initial[20..]);
        assert_eq!(initial.len(), 24 + 8 * 81 + 8 * n);
        assert_eq!(paths.len(), 8 * n);
        let mut seen = BTreeSet::new();
        let mut pending = 0;
        let mut reader = pending_file.unwrap();
        let mut item = [0u8; 8];
        let mut cursor = 24;
        let mut done = 0;
        let mut total = [0usize; 23];
        for group in 0..81 {
            let q = le(&initial[cursor..]);
            let size = le(&initial[cursor + 4..]);
            assert!(q < N_Q && seen.insert(q) && t.norm[q].0 == hdr[1]);
            cursor += 8;
            let rows = &initial[cursor..cursor + 8 * size];
            let plans = &paths[8 * done..8 * (done + size)];
            reader.read_exact(&mut item).unwrap();
            assert_eq!(le(&item), q);
            let group_end = pending + le(&item[4..]);
            assert!(group_end <= pending_count);
            let mut prev = None;
            for (row, plan) in rows.chunks_exact(8).zip(plans.chunks_exact(8)) {
                let (b, c) = (le(row), le(&row[4..]));
                assert!(b < (1 << 24) && c < N_C);
                let v = t.rank[b] as usize;
                assert!((hdr[2]..hdr[3]).contains(&v) && prev.is_none_or(|p| p < (v, c)));
                prev = Some((v, c));
                if plan == [255; 8] {
                    reader.read_exact(&mut item).unwrap();
                    assert_eq!(item.as_slice(), row);
                    pending += 1;
                }
            }
            assert_eq!(pending, group_end);
            let hist = rows
                .par_chunks_exact(8)
                .zip(plans.par_chunks_exact(8))
                .fold(
                    || [0usize; 23],
                    |mut h, (row, plan)| {
                        let bits = u64::from_le_bytes(plan.try_into().unwrap());
                        if bits != u64::MAX {
                            let d = (bits >> 44) & 15;
                            assert!(d <= 11);
                            let key = (q, le(&row[4..]), le(row) as u32);
                            let (_, moves) = replay(key, d, bits & !(15u64 << 44), None);
                            h[moves.len()] += 1;
                        }
                        h
                    },
                )
                .reduce(|| [0; 23], |a, b| std::array::from_fn(|j| a[j] + b[j]));
            for j in 0..23 {
                total[j] += hist[j];
            }
            cursor += 8 * size;
            done += size;
            if group % 10 == 0 {
                eprintln!(
                    "groups {} checked {} pending {}",
                    group + 1,
                    done,
                    pending
                );
            }
        }
        assert_eq!(done, n);
        assert_eq!(reader.read(&mut item).unwrap(), 0);
        assert_eq!(pending_count, pending);
        assert_eq!(cursor, initial.len());
        assert_eq!(total.iter().sum::<usize>() + pending, n);
        eprintln!(
            "initial {n} verified {} remaining {} lengths {:?}",
            n - pending,
            pending,
            total
        );
        return;
    }
    let (input, mut left) = frontier(&args[3]);
    assert_eq!(hdr, input);
    let n = left.len();
    let mut output = io::BufWriter::new(io::stdout().lock());
    let mut extra = None;
    let mut detours = fs::read_to_string(&args[5]).unwrap();
    let traced = detours.lines().count();
    assert_eq!(traced + rest.len(), n);
    if args.len() == 7 {
        let s = fs::read_to_string(&args[6]).unwrap();
        let parts: Vec<_> = s
            .split_whitespace()
            .map(|v| v.parse::<u64>().unwrap())
            .collect();
        let [key, score, w]: [u64; 3] = parts.try_into().unwrap();
        assert!(key < (27 * N_MSET) as u64 && score >> 20 <= 16 && (score & 0xfffff) < N_H as u64);
        let mut entry = [0u8; 12];
        entry[..4].copy_from_slice(&(score as u32).to_le_bytes());
        entry[4..].copy_from_slice(&w.to_le_bytes());
        extra = Some((key as usize, entry));
        // Recheck every surviving point without a detour. The extra word
        // is a candidate only. The physical checks below remain mandatory.
        if !detours.is_empty() && !detours.ends_with('\n') {
            detours.push('\n');
        }
        for &(q, c, b) in &rest {
            detours.push_str(&format!("{q} {c} {b} 0 {}\n", (q as u64) << 48));
        }
    }
    let mut hist = [0usize; 23];
    for (i, line) in detours.lines().enumerate() {
        let fields: Vec<_> = line
            .split_whitespace()
            .map(|x| x.parse::<u64>().unwrap())
            .collect();
        let [q, c, b, d, code]: [u64; 5] = fields.try_into().unwrap();
        assert!(q < N_Q as u64 && c < N_C as u64 && b < (1 << 24) && d <= 12);
        let key = (q as usize, c as usize, b as u32);
        assert_eq!(rest.contains(&key), i >= traced);
        assert!(left.remove(&key), "duplicate or unknown initial point");
        let (raw, indices) = replay(key, d, code, extra.filter(|_| i >= traced));
        let moves: Vec<_> = indices.into_iter().map(phys_move).collect();
        assert!(is_solved_physical(&apply_physical(&raw, &moves)));
        hist[moves.len()] += 1;
        output.write_all(&raw.map(|x| x + b'0')).unwrap();
        writeln!(output, "\t{}", format_moves(&moves)).unwrap();
    }
    if extra.is_some() {
        assert!(left.is_empty());
    } else {
        assert_eq!(
            left, rest,
            "the survivor set must equal the input minus all verified rows"
        );
    }
    output.flush().unwrap();
    eprintln!(
        "initial {n} verified {} remaining {} lengths {:?}",
        n - left.len(),
        left.len(),
        hist
    );
    for key in left {
        let raw = start(key, &inv).cube().to_stickers();
        eprintln!(
            "left {:?} {}",
            key,
            String::from_utf8(raw.map(|x| x + b'0').to_vec()).unwrap()
        );
    }
}
