// Build normalized requests for actual ten-move entrances. Recover a complete
// physical solution from a returned prefix. GPU output is always untrusted.
// Every word is checked on the original 72 stickers before it can be cached.
use super::*;
use omelettehedron::{
    chen::{p2bfs::solve::Views, tables::P2},
    cube::{conjugate_move, SWAP_AB},
    geometry::transpose,
    notation::{apply_physical, format_moves, is_solved_physical, solution_to_physical, Frame},
    prune::Table2,
};
use std::{
    collections::{BTreeSet, HashSet},
    fs,
    io::{BufWriter, Write},
    path::Path,
};
fn stickers(raw: &str) -> [u8; 72] {
    assert!(raw.bytes().all(|v| v >= b'0' && v <= b'7'));
    raw.bytes()
        .map(|c| c - b'0')
        .collect::<Vec<_>>()
        .try_into()
        .unwrap()
}
fn encode(w: &[usize]) -> u64 {
    assert!(w.len() <= 15);
    w.iter().rev().fold(1, |a, &m| (a << 4) | m as u64)
}
fn decode(mut v: u64) -> Vec<usize> {
    if v >> 63 != 0 {
        v &= (1 << 63) - 1;
        let mut word = vec![(v % 16) as usize];
        v /= 16;
        for _ in 1..16 {
            let x = (v % 15) as usize;
            word.push(x + usize::from(x >= *word.last().unwrap()));
            v /= 15;
        }
        assert_eq!(v, 0);
        return word;
    }
    let mut w = vec![];
    while v > 1 {
        w.push((v & 15) as usize);
        v >>= 4;
    }
    assert_eq!(v, 1);
    w
}
// Recover each ten-turn physical prefix, with the original stickers as
// the reference frame. Pair normalization is independently checked later.
pub fn physical_routes() {
    use std::io::BufRead;
    let mut output = BufWriter::new(fs::File::create("routes.tsv").unwrap());
    let mut count = 0;
    for line in std::io::BufReader::new(fs::File::open("sources.txt").unwrap()).lines() {
        let line = line.unwrap();
        let mut fields = line.split_whitespace();
        let raw = fields.next().unwrap();
        let side: usize = fields.next().unwrap().parse().unwrap();
        let mut w = decode(fields.next().unwrap().parse().unwrap());
        let _k = fields.next().unwrap();
        let q: usize = fields.next().unwrap().parse().unwrap();
        assert!(fields.next().is_none() && side <= 1 && w.len() == 10);
        let x = Cube::from_stickers(&stickers(raw)).unwrap();
        if side == 1 {
            let want = x.conjugate(&SWAP_AB).unwrap().apply_seq(&w);
            for m in &mut w {
                *m = conjugate_move(*m, &transpose(&SWAP_AB));
            }
            assert_eq!(x.apply_seq(&w).conjugate(&SWAP_AB).unwrap(), want);
        }
        let phys = solution_to_physical(Frame::identity(), &w, false);
        assert_eq!(phys.len(), 10);
        writeln!(output, "{raw}\t{side}\t{q}\t{}", format_moves(&phys)).unwrap();
        count += 1;
    }
    output.flush().unwrap();
    println!("physical prefixes {count}");
}

pub fn prepare(finish: bool) {
    let s = space();
    let t = Tables::new(s);
    let views = Views::new();
    let inv = transfer::corner_inverse(s);
    let ix = AeSym::new(true);
    let d = (!finish).then(|| Table2::load(Path::new("phase1.bin"), ix.size()).unwrap());
    let mut sources = BufWriter::new(fs::File::create("sources.txt").unwrap());
    let mut queries = BufWriter::new(fs::File::create("queries.bin").unwrap());
    let mut keys = HashMap::new();
    let mut routes = HashMap::new();
    let mut names = BTreeSet::new();
    for file in std::env::args().skip(2) {
        for line in fs::read_to_string(file).unwrap().lines() {
            names.insert(line.split_whitespace().next().unwrap().to_string());
        }
    }
    let mut attempts = 0;
    let mut both = 0;
    for raw in &names {
        let x = Cube::from_stickers(&stickers(raw)).unwrap();
        let mut used = HashSet::new();
        for side in 0..if finish { 1 } else { 2 } {
            let y = if side == 0 {
                x
            } else {
                x.conjugate(&SWAP_AB).unwrap()
            };
            let ways = routes.entry((y.ep, y.xa)).or_insert_with(|| {
                if finish {
                    // Already in the finish set, so there is no first-phase word.
                    return vec![Vec::<usize>::new()];
                }
                let d = d.as_ref().unwrap();
                let i = ix.index(&Coords::of(&y));
                if d.get(i) == 2 {
                    assert!([4121835715, 4124943795, 4127405819].contains(&i));
                    return vec![];
                }
                assert_eq!(d.get(i), 1);
                let mut result = vec![];
                transfer::paths(&ix, d, y, 10, &mut vec![], &mut result);
                let mut seen = HashSet::new();
                result
                    .into_iter()
                    .filter_map(|(z, w)| seen.insert(z).then_some(w))
                    .take(24)
                    .collect()
            });
            for w in ways.iter() {
                let z = y.apply_seq(w);
                let p = views.of_p2(&P2::of(&z).unwrap());
                let xb = p.xb[..12].try_into().unwrap();
                let rank = t.rank[pack(perm(xb, inv[p.pc as usize]))] as usize;
                let (shape, images) = &t.norm[p.q as usize];
                let (k, e) = images[0];
                let key = shape * N_MSET + t.sym_b[k][rank] as usize;
                let h = e as usize * N_C + s.corners.sym[p.pc as usize][k] as usize;
                let id = keys.len();
                let q = *keys.entry((key, h)).or_insert_with(|| {
                    queries.write_all(&(key as u32).to_le_bytes()).unwrap();
                    queries.write_all(&(h as u32).to_le_bytes()).unwrap();
                    id
                });
                if used.insert(q) {
                    writeln!(sources, "{raw} {side} {} {k} {q}", encode(w)).unwrap();
                    attempts += 1;
                }
            }
        }
        if used.is_empty() {
            both += 1;
        }
    }
    queries.flush().unwrap();
    sources.flush().unwrap();
    println!(
        "starts {} no_ten_moves {both} routes {attempts} unique_queries {}",
        names.len(),
        keys.len()
    );
}

// A word from the subgroup identity to the requested relative element.
pub(super) fn suffix(s: &Space, g: &Group, mut delta: usize) -> Vec<usize> {
    let mut back = vec![];
    while delta != 0 {
        let mut step = None;
        for (i, m) in a_turns(s).into_iter().enumerate() {
            for j in 0..2 {
                let k = m ^ j;
                let c = s.corners.next[delta / N_E][k] as usize;
                let e = plus(delta % N_E, [1, 3, 9, 27][i] * (j + 1));
                let h = c * N_E + e;
                if g.dist[h] + 1 == g.dist[delta] {
                    step = Some((k, h));
                }
            }
        }
        let (k, h) = step.unwrap();
        back.push(k ^ 1);
        delta = h;
    }
    back.reverse();
    back
}
pub(super) fn fixed_end(
    views: &Views,
    rotations: &[omelettehedron::geometry::Mat],
    z: Cube,
    back: &[usize],
) -> Vec<usize> {
    let p = views.of_p2(&P2::of(&z).unwrap());
    views.to_fixed(&p, back).unwrap_or_else(|| {
        // During a return excursion the intermediate pattern need not
        // exist in P2. Track the full physical frame across these steps.
        rotations
            .iter()
            .find_map(|&r| {
                let mut frame = Frame(r);
                let v: Vec<_> = back
                    .iter()
                    .map(|&m| {
                        let pm = omelettehedron::chen::p2bfs::solve::phys_move(m);
                        let (k, next) = frame.to_internal(pm);
                        frame = next;
                        k
                    })
                    .collect();
                (z.apply_seq(&v) == Cube::solved()).then_some(v)
            })
            .expect("no physical frame solves the requested position")
    })
}
pub fn replay() {
    use std::io::BufRead;
    let s = space();
    let t = Tables::new(s);
    let g = Group::new(s);
    let rel = Relative::new(s);
    let views = Views::new();
    let mut out = BufWriter::new(fs::File::create("recovered.tsv").unwrap());
    let ans = fs::read("answers.bin").unwrap();
    let qs = fs::read("queries.bin").unwrap();
    assert_eq!(ans.len(), qs.len());
    let mut solved = HashSet::new();
    let mut seen = HashSet::new();
    let mut lens = [0; 33];
    let cache = std::env::args().any(|a| a == "--cache");
    if cache {
        fs::create_dir_all("exception-cache").unwrap();
    }
    let mut added = 0;
    let mut shifts = HashMap::new();
    let exact = excursions::Exact::new(s);
    let rotations = omelettehedron::geometry::rotation_group();
    for line in std::io::BufReader::new(fs::File::open("sources.txt").unwrap()).lines() {
        let line = line.unwrap();
        let mut fields = line.split_whitespace();
        let raw = fields.next().unwrap();
        if solved.contains(raw) {
            continue;
        }
        seen.insert(raw.to_string());
        let side = fields.next().unwrap() == "1";
        let mut w = decode(fields.next().unwrap().parse().unwrap());
        let k: usize = fields.next().unwrap().parse().unwrap();
        let i: usize = fields.next().unwrap().parse().unwrap();
        let v = u64::from_le_bytes(ans[i * 8..i * 8 + 8].try_into().unwrap());
        if v == 0 {
            continue;
        }
        let mut prefix = decode(v);
        let h = u32::from_le_bytes(qs[i * 8 + 4..i * 8 + 8].try_into().unwrap()) as usize;
        let target = (h % N_C) * N_E + h / N_C;
        let q = exact.endpoint(s, &prefix);
        let mut c = 0;
        for &m in &prefix {
            c = s.corners.next[c][m] as usize;
        }
        let &(_, e) = t.norm[q].1.iter().find(|(j, _)| *j == 0).unwrap();
        let delta = rel.delta(&g, c * N_E + e as usize, target);
        let shift = shifts.entry(delta).or_insert_with(|| suffix(s, &g, delta));
        prefix.extend_from_slice(shift);
        assert!(prefix.len() <= 22);
        let back: Vec<_> = prefix
            .iter()
            .rev()
            .map(|m| t.rename[k].iter().position(|n| n == m).unwrap() ^ 1)
            .collect();
        let raw_st = stickers(raw);
        let x = Cube::from_stickers(&raw_st).unwrap();
        let y = if side {
            x.conjugate(&SWAP_AB).unwrap()
        } else {
            x
        };
        let z = y.apply_seq(&w);
        let end = fixed_end(&views, &rotations, z, &back);
        w.extend(end);
        if side {
            for m in &mut w {
                *m = conjugate_move(*m, &transpose(&SWAP_AB));
            }
        }
        assert_eq!(x.apply_seq(&w), Cube::solved());
        let word = solution_to_physical(Frame::identity(), &w, false);
        assert!(word.len() <= 32 && is_solved_physical(&apply_physical(&raw_st, &word)));
        let text = format_moves(&word);
        writeln!(out, "{raw}\t{text}").unwrap();
        if cache {
            let name = format!("exception-cache/{raw}");
            if !Path::new(&name).exists() {
                let tmp = format!("{name}.gpu-part");
                fs::write(&tmp, &text).unwrap();
                match fs::hard_link(&tmp, &name) {
                    Ok(()) => added += 1,
                    Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => {}
                    Err(e) => panic!("cannot publish checked word: {e}"),
                }
                fs::remove_file(tmp).unwrap();
            }
        }
        lens[word.len()] += 1;
        solved.insert(raw.to_string());
    }
    out.flush().unwrap();
    println!(
        "requested {} recovered {} cached {added} lengths {lens:?}",
        seen.len(),
        solved.len()
    );
}

#[cfg(test)]
mod tests {
    use super::{decode, encode};

    #[test]
    fn prefix_encoding() {
        for d in 0..=15 {
            let word = (0..d).map(|i| (i * 7 + 3) % 16).collect::<Vec<_>>();
            assert_eq!(decode(encode(&word)), word);
        }
        // Exercise the base-15 answer extension on every possible
        // adjacent turn and at both endpoints of the encoded range.
        for code in [0, 16 * 15u64.pow(15) - 1]
            .into_iter()
            .chain((0..16 * 15).map(|x| x * 15u64.pow(10) + 1234))
            .chain(0..16 * 15)
        {
            let w = decode(code | 1u64 << 63);
            assert_eq!(w.len(), 16);
            let mut value = w[0] as u64;
            let mut place = 16;
            for pair in w.windows(2) {
                assert!(pair[1] < 16 && pair[0] != pair[1]);
                value += place * (pair[1] - usize::from(pair[1] > pair[0])) as u64;
                place *= 15;
            }
            assert_eq!(value, code);
        }
    }
}
