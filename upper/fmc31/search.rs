//! Matched entrance-boundary experiment. Keys are terminal pattern-view
//! positions. All paths below are physical, with NO frame changes.
use super::*;
use excursions::step;
use omelettehedron::cube::defs;
use std::io::BufWriter;
type Pos = (Perm, Perm);

fn cube((xa, ep): Pos) -> Cube {
    Cube {
        xa,
        ep,
        ..Cube::solved()
    }
}
fn native(m: usize) -> usize {
    let p = phys_move(m);
    [2, 4, 6, 0, 7, 1, 5, 3][p.face] + 8 * usize::from((p.face.count_ones() % 2 == 0) ^ !p.cw)
}
fn word(w: &[usize]) -> String {
    w.iter()
        .map(|&m| char::from_digit(native(m) as u32, 16).unwrap())
        .collect()
}
fn rawstr(x: &[u8; 72]) -> String {
    x.iter().map(|v| char::from(b'0' + v)).collect()
}

struct Graph {
    s: &'static Space,
    moves: [Pos; 16],
}
impl Graph {
    fn new(s: &'static Space) -> Self {
        Self {
            s,
            moves: s
                .pat
                .pmove
                .map(|x| excursions::action(&defs().sm.face_turn((x / 2) as usize, x % 2 == 0))),
        }
    }
    fn pos(&self, q: usize) -> Pos {
        self.s.cfgs[self.s.pat.cfg[q] as usize]
    }
    fn incoming(&self, q: usize) -> Vec<usize> {
        (0..16)
            .filter(|&b| {
                self.s
                    .id(&cube(step(self.pos(q), self.moves[b ^ 1])))
                    .is_none()
            })
            .collect()
    }
    // For each possible final turn find the first exact distance-nine lift.
    // Prefer unique descending transitions, with a bounded search for that
    // preference only. Failure to find a lift is never silently discarded.
    fn templates(&self, path: &str, qs: &BTreeSet<usize>, out: &mut impl Write) {
        let ix = AeSym::new(true);
        let data = fs::read(path).unwrap();
        assert_eq!(data.len(), ix.size().div_ceil(2));
        let rank = |x| {
            let k = ix.index(&Coords::of(&cube(x)));
            (data[k / 2] >> (4 * (k % 2))) & 15
        };
        fn ascend(
            g: &Graph,
            rank: &impl Fn(Pos) -> u8,
            x: Pos,
            p: &mut Vec<usize>,
            max_down: usize,
            fuel: &mut usize,
        ) -> bool {
            if *fuel == 0 {
                return false;
            }
            *fuel -= 1;
            let d = rank(x);
            assert_eq!(d as usize, p.len());
            let mut up = vec![];
            let mut down = 0;
            for m in 0..16 {
                let y = step(x, g.moves[m]);
                let r = rank(y);
                assert!(r.abs_diff(d) <= 1);
                if r < d {
                    down += 1
                }
                if r > d {
                    up.push((m, y))
                }
            }
            if down > max_down {
                return false;
            }
            if d == 9 {
                return true;
            }
            for (m, y) in up {
                p.push(m);
                if ascend(g, rank, y, p, max_down, fuel) {
                    return true;
                }
                p.pop();
            }
            false
        }
        for &q in qs {
            let z = self.pos(q);
            assert_eq!(rank(z), 0);
            for b in self.incoming(q) {
                let pred = step(z, self.moves[b ^ 1]);
                let mut p = vec![b ^ 1];
                let cap = [1, 2, 16]
                    .into_iter()
                    .find(|&d| ascend(self, &rank, pred, &mut p, d, &mut 5000))
                    .unwrap();
                let prefix: Vec<_> = p.iter().rev().map(|m| m ^ 1).collect();
                let mut y = z;
                let mut downs = String::new();
                for &m in &p {
                    y = step(y, self.moves[m]);
                    let n = self
                        .moves
                        .iter()
                        .filter(|&&v| rank(step(y, v)) < rank(y))
                        .count();
                    downs.push(char::from_digit(n as u32, 16).unwrap());
                }
                writeln!(out, "{q}\t{}\t{}\t{cap}\t{downs}", native(b), word(&prefix)).unwrap();
            }
        }
    }
}

// Each entry supplies a possible return to frame zero. Sorting by
// length *after* the seam lets us compare with the normal 9, 10, ... search.
struct Route {
    b: usize,
    path: Vec<usize>,
    q: usize,
    back: bool,
    first: bool,
}
impl Route {
    fn cost(&self) -> usize {
        self.path.len() - usize::from(self.back)
    }
}
impl Graph {
    fn routes(&self, q: usize, depth: usize) -> Vec<Route> {
        fn visit(
            g: &Graph,
            x: Pos,
            b: usize,
            p: &mut Vec<usize>,
            depth: usize,
            first: bool,
            out: &mut Vec<Route>,
        ) {
            let back = p[0] == (b ^ 1);
            let opt = g.s.id(&cube(x));
            let prev = phys_move(*p.last().unwrap()).face;
            if let Some(id) = opt {
                if !is_a_face(prev) {
                    let q = g.s.pat.of_cfg[id as usize] as usize;
                    // Prevent any missed geodesic replacement if a nonidentity
                    // configuration frame should occur in another frontier.
                    if g.pos(q) == x {
                        out.push(Route {
                            b,
                            path: p.clone(),
                            q,
                            back,
                            first,
                        });
                    } else {
                        assert!(p.len() - usize::from(back) > 1);
                    }
                }
            }
            if p.len() == depth {
                return;
            }
            for m in 0..16 {
                let f = phys_move(m).face;
                if f == prev {
                    continue;
                }
                // Keep both spellings at the first seam. Otherwise order
                // commuting opposites and forbid reducible X opp(X) X.
                if p.len() > 1 && f + prev == 7 && (f < prev || f == phys_move(p[p.len() - 2]).face)
                {
                    continue;
                }
                p.push(m);
                visit(
                    g,
                    step(x, g.moves[m]),
                    b,
                    p,
                    depth,
                    first && opt.is_none(),
                    out,
                );
                p.pop();
            }
        }
        let mut out = vec![];
        let z = self.pos(q);
        for b in self.incoming(q) {
            assert!(!is_a_face(phys_move(b).face));
            for m in [b, b ^ 1] {
                visit(
                    self,
                    step(z, self.moves[m]),
                    b,
                    &mut vec![m],
                    depth,
                    true,
                    &mut out,
                );
            }
            // Every alternate last turn from the predecessor, including
            // using the inverse of b, must be represented at cost one.
            let pred = step(z, self.moves[b ^ 1]);
            for v in 0..16 {
                if v == b {
                    continue;
                }
                if self.s.id(&cube(step(pred, self.moves[v]))).is_some() {
                    let alt = if v == (b ^ 1) {
                        vec![b]
                    } else {
                        vec![b ^ 1, v]
                    };
                    assert!(out.iter().any(|r| r.b == b && r.path == alt));
                }
            }
        }
        out.sort_by_key(|r| (r.cost(), !r.first, r.back));
        out
    }
}

struct Db {
    s: &'static Space,
    inv: Vec<Perm>,
    t: Tables,
    g: Group,
    rel: Relative,
    exact: excursions::Exact,
    data: Vec<u8>,
    offsets: Vec<usize>,
}
impl Db {
    fn new(s: &'static Space, path: &str) -> Self {
        let data = fs::read(path).unwrap();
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
        Self {
            s,
            inv: corner_inverse(s),
            t: Tables::new(s),
            g: Group::new(s),
            rel: Relative::new(s),
            exact: excursions::Exact::new(s),
            data,
            offsets,
        }
    }
    fn finish(&self, p: PState, max: usize) -> Option<(usize, Vec<usize>)> {
        let rank = self.t.rank[pack(perm(
            p.xb[..12].try_into().unwrap(),
            self.inv[p.pc as usize],
        ))] as usize;
        let (shape, ways) = &self.t.norm[p.q as usize];
        let mut best = None;
        let mut bound = max + 1;
        for &(sym, e) in ways {
            let k = shape * N_MSET + self.t.sym_b[sym][rank] as usize;
            let c = self.s.corners.sym[p.pc as usize][sym] as usize;
            for entry in self.data[self.offsets[k] + 4..self.offsets[k + 1]].chunks_exact(12) {
                let score = le(entry);
                let h = score & 0xfffff;
                assert!(h < N_H && score >> 20 <= 16);
                let delta =
                    self.rel
                        .delta(&self.g, (h % N_C) * N_E + h / N_C, c * N_E + e as usize);
                let cost = (score >> 20) + self.g.dist[delta] as usize;
                if cost < bound {
                    bound = cost;
                    best = Some((
                        sym,
                        k,
                        score,
                        delta,
                        u64::from_le_bytes(entry[4..].try_into().unwrap()),
                    ));
                }
            }
        }
        let (sym, k, score, delta, w) = best?;
        let mut from =
            point_replay::normalized(self.s, &self.t, &self.inv, &self.exact, k, score as u32, w);
        from.extend(recover::suffix(self.s, &self.g, delta));
        let sol: Vec<_> = from
            .iter()
            .rev()
            .map(|m| self.t.rename[sym].iter().position(|n| n == m).unwrap() ^ 1)
            .collect();
        assert_eq!(sol.len(), bound);
        Some((self.g.dist[delta] as usize, sol))
    }
    fn moved(&self, mut p: PState, r: &Route) -> PState {
        p.q = r.q as u16;
        for &m in &r.path {
            p.pc = self.s.corners.next[p.pc as usize][m];
            let x = perm(p.xb[..12].try_into().unwrap(), self.s.pat.xb_src[m]);
            p.xb[..12].copy_from_slice(&x);
        }
        p
    }
    fn run(
        &self,
        graph: &Graph,
        keys: &BTreeSet<Key>,
        qs: &BTreeSet<usize>,
        depth: usize,
        limit: usize,
        out: &mut impl Write,
    ) {
        let turns: [[u8; 72]; 16] = std::array::from_fn(|m| {
            apply_physical(&std::array::from_fn(|i| i as u8), &[phys_move(m)])
        });
        let play = |mut state: [u8; 72], w: &[usize]| {
            for &m in w {
                state = turns[m].map(|u| state[u as usize])
            }
            state
        };
        for &q in qs {
            let routes = graph.routes(q, depth);
            let incoming = graph.incoming(q);
            let mut counts = vec![0; depth + 1];
            let mut hits = counts.clone();
            for r in &routes {
                counts[r.cost()] += 1
            }
            eprintln!("q {q} incoming {} routes {counts:?}", incoming.len());
            let clock = Instant::now();
            let mut lookups = 0usize;
            for &key in keys.iter().filter(|k| k.0 == q).take(limit) {
                let p = start(key, &self.inv);
                assert_eq!(self.t.norm[q].0, 14);
                assert!(self.finish(p, 22).is_none());
                let raw = p.cube().to_stickers();
                let mut found = [false; 16];
                write!(out, "{q}\t{}\t{}\t{}", key.1, key.2, rawstr(&raw)).unwrap();
                for r in &routes {
                    let b = r.b;
                    if found[b] {
                        continue;
                    }
                    let y = self.moved(p, r);
                    lookups += 1;
                    let Some((shift, tail)) = self.finish(y, 23 - r.cost()) else {
                        continue;
                    };
                    let mut w = r.path.clone();
                    w.extend(tail);
                    assert!((23..=24).contains(&w.len()));
                    assert_eq!(play(raw, &r.path), y.cube().to_stickers());
                    assert!(is_solved_physical(&play(raw, &w)));
                    let mut reduced = vec![];
                    if !r.back {
                        reduced.push(b ^ 1)
                    }
                    reduced.extend_from_slice(&w[1..]);
                    assert!(reduced.len() <= 23);
                    assert!(is_solved_physical(&play(play(raw, &[b ^ 1]), &reduced)));
                    found[b] = true;
                    hits[r.cost()] += 1;
                    write!(
                        out,
                        "\t{}:{}:{}:{}:{}",
                        native(b),
                        r.path.len(),
                        shift,
                        u8::from(r.first),
                        word(&w)
                    )
                    .unwrap();
                }
                writeln!(out).unwrap();
            }
            eprintln!(
                "q {q} hits {hits:?} lookups {lookups} {:.3}s",
                clock.elapsed().as_secs_f64()
            );
        }
    }
}

pub(crate) fn run() {
    let args: Vec<_> = std::env::args().collect();
    assert_eq!(
        args.len(),
        7,
        "anchors --fmc31 open.brf ranks.bin|words.bin output templates|search|pilot depth"
    );
    let (hdr, keys) = frontier(&args[2]);
    assert_eq!((hdr[1], hdr[2], hdr[3], hdr[4]), (14, 0, N_MSET, 22));
    assert_eq!(keys.len(), 73_203);
    let qs = keys.iter().map(|k| k.0).collect::<BTreeSet<_>>();
    let g = Graph::new(space());
    for m in 0..16 {
        assert_eq!(native(m ^ 1), native(m) ^ 8)
    }
    let mut out = BufWriter::new(fs::File::create(&args[4]).unwrap());
    match args[5].as_str() {
        "templates" => g.templates(&args[3], &qs, &mut out),
        "search" | "pilot" => {
            let depth = args[6].parse().unwrap();
            assert!((2..=6).contains(&depth));
            let db = Db::new(g.s, &args[3]);
            db.run(
                &g,
                &keys,
                &qs,
                depth,
                if args[5] == "pilot" { 128 } else { usize::MAX },
                &mut out,
            )
        }
        _ => panic!("unknown fmc31 mode"),
    }
    out.flush().unwrap();
}
