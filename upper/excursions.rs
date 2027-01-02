// First returns to the unrotated pattern configurations. All 16 physical
// moves are allowed during the excursion. We use the small projection
// only to generate candidate words, then replay them on exact configurations.
use omelettehedron::{
    chen::space::{space, Space},
    cube::defs,
    geometry::{is_a_face, rotation_group},
};
use std::{
    collections::{HashMap, HashSet},
    io::{BufWriter, Write},
    time::Instant,
};
type Perm = [u8; 12];
type State = (Perm, Perm);
const NO: u32 = u32::MAX;
fn gather(p: &[usize], a: &[usize; 12]) -> Perm {
    let mut q = [255; 12];
    for (i, &s) in a.iter().enumerate() {
        let j = a.iter().position(|&x| x == p[s]).unwrap();
        q[j] = i as u8;
    }
    q
}
pub(super) fn action(p: &[usize]) -> State {
    let d = defs();
    (gather(p, &d.a_pos), gather(p, &d.edge_slots.map(|a| a[0])))
}
pub(super) fn step(s: State, m: State) -> State {
    (m.0.map(|i| s.0[i as usize]), m.1.map(|i| s.1[i as usize]))
}
/// Recompute the final pattern even if the prefix temporarily leaves T.
pub(super) struct Exact {
    moves: [State; 16],
    index: HashMap<State, usize>,
}
impl Exact {
    pub(super) fn new(s: &Space) -> Self {
        let d = defs();
        let moves = s
            .pat
            .pmove
            .map(|x| action(&d.sm.face_turn((x / 2) as usize, x % 2 == 0)));
        let index = s
            .pat
            .cfg
            .iter()
            .enumerate()
            .map(|(q, &id)| (s.cfgs[id as usize], q))
            .collect();
        Self { moves, index }
    }
    pub(super) fn endpoint(&self, s: &Space, prefix: &[usize]) -> usize {
        let start = s.cfgs[s.pat.cfg[0] as usize];
        self.index[&prefix.iter().fold(start, |x, &m| step(x, self.moves[m]))]
    }
}

// Edge triples of each A colour may be independently cyclically relabelled.
// Record their parity when read in increasing position order.
fn key(s: State) -> u64 {
    let d = defs();
    let mut v = 0;
    for c in s.0 {
        v = v * 4 + c as u64;
    }
    let mut p = 0u64;
    let mut seen = [0u16; 4];
    for e in s.1 {
        let a = d.edge_atri[e as usize] as usize;
        p ^= (((seen[a] >> e).count_ones() & 1) as u64) << a;
        seen[a] |= 1 << e;
        v = v * 4 + a as u64;
    }
    v * 16 + p
}
struct Graph {
    boundary: Option<(Vec<State>, HashMap<u64, u32>)>,
    next: Vec<[u32; 16]>,
    depth: Vec<u8>,
    outside: Vec<bool>,
    moves: [State; 16],
    allow: [u16; 17],
    goals: Vec<Vec<u16>>,
    exact: HashMap<State, u16>,
}
impl Graph {
    fn build(s: &Space, top: usize) -> Self {
        let r = (top / 2).min(4) as u8;
        let d = defs();
        let moves = s
            .pat
            .pmove
            .map(|x| action(&d.sm.face_turn((x / 2) as usize, x % 2 == 0)));
        let exact: HashMap<_, _> = s
            .pat
            .cfg
            .iter()
            .enumerate()
            .map(|(q, &id)| (s.cfgs[id as usize], q as u16))
            .collect();
        assert_eq!(exact.len(), 37260);
        let mut goals = vec![vec![]; 460];
        let mut index = HashMap::new();
        let mut states = vec![];
        for (q, &id) in s.pat.cfg.iter().enumerate() {
            let x = s.cfgs[id as usize];
            let j = *index.entry(key(x)).or_insert_with(|| {
                states.push(x);
                states.len() as u32 - 1
            });
            goals[j as usize].push(q as u16);
            for (m, &a) in moves.iter().enumerate() {
                assert_eq!(
                    exact.get(&step(x, a)).copied().unwrap_or(u16::MAX),
                    s.pat.next[q][m]
                );
            }
        }
        assert!(goals.iter().all(|g| g.len() == 81));
        let mut near = HashSet::new();
        for rot in rotation_group() {
            let a = action(&d.sm.whole(&rot));
            for &x in &states {
                let y = step(x, a);
                near.insert(key(y));
                for &m in &moves {
                    near.insert(key(step(y, m)));
                }
            }
        }
        assert_eq!(near.len(), 5520 + 41280);
        let mut next = vec![];
        let mut depth = vec![0u8; states.len()];
        let mut outside = vec![];
        while next.len() < states.len() {
            let j = next.len();
            let x = states[j];
            let cost = depth[j];
            outside.push(!near.contains(&key(x)));
            let row = moves.map(|m| {
                let y = step(x, m);
                let k = key(y);
                if cost == r {
                    return index.get(&k).copied().unwrap_or(NO);
                }
                *index.entry(k).or_insert_with(|| {
                    states.push(y);
                    depth.push(cost + 1);
                    states.len() as u32 - 1
                })
            });
            next.push(row);
        }
        for (i, row) in next.iter().enumerate() {
            for (m, &j) in row.iter().enumerate() {
                if j != NO {
                    assert_eq!(next[j as usize][m ^ 1], i as u32);
                }
            }
        }
        let allow = std::array::from_fn(|last| {
            let mut a = 0;
            for m in 0..16 {
                let x = s.pat.pmove[m] / 2;
                if last < 16 {
                    let y = s.pat.pmove[last] / 2;
                    if x == y || (x + y == 7 && !is_a_face(x as usize)) {
                        continue;
                    }
                }
                a |= 1 << m;
            }
            a
        });
        for i in 0..=r {
            println!(
                "layer {i} states {} outside_radius_one {}",
                depth.iter().filter(|&&d| d == i).count(),
                depth
                    .iter()
                    .zip(&outside)
                    .filter(|&(&d, &b)| d == i && b)
                    .count()
            );
        }
        Self {
            boundary: (top == 10).then_some((states, index)),
            next,
            depth,
            outside,
            moves,
            allow,
            goals,
            exact,
        }
    }
    fn walk(
        &self,
        i: usize,
        word: u64,
        last: usize,
        n: usize,
        outside: bool,
        top: usize,
        paths: &mut Vec<(u64, usize, bool)>,
    ) {
        let mut choices = self.allow[last];
        while choices != 0 {
            let m = choices.trailing_zeros() as usize;
            choices &= choices - 1;
            let q = self.next[i][m];
            if q == NO {
                // Leaving radius four and returning costs at least ten moves.
                // Only step five can be missing. Step six must return to
                // layer four, so no radius-five vertices need to be stored.
                if top == 10 && n == 4 {
                    let (states, index) = self.boundary.as_ref().unwrap();
                    assert_eq!(self.depth[i], 4);
                    let x = step(states[i], self.moves[m]);
                    let mut second = self.allow[m];
                    while second != 0 {
                        let k = second.trailing_zeros() as usize;
                        second &= second - 1;
                        if let Some(&j) = index.get(&key(step(x, self.moves[k]))) {
                            assert_eq!(self.depth[j as usize], 4);
                            let w = word | (m as u64) << 16 | (k as u64) << 20;
                            self.walk(j as usize, w, k, 6, true, top, paths);
                        }
                    }
                }
                continue;
            }
            let j = q as usize;
            let d = self.depth[j] as usize;
            if n + 1 + d > top {
                continue;
            }
            let w = word | (m as u64) << (4 * n);
            if d == 0 {
                if n != 0 {
                    paths.push((w, n + 1, outside));
                }
            } else {
                self.walk(j, w, m, n + 1, outside || self.outside[j], top, paths);
            }
        }
    }
}
pub fn enumerate(top: usize, mut take: impl FnMut(u16, u16, u16, u64, bool)) {
    assert!((2..=8).contains(&top));
    let start = Instant::now();
    let s = space();
    let g = Graph::build(s, top);
    eprintln!("built {:?}", start.elapsed());
    let mut count = [[0u64; 2]; 10];
    let mut totals = [0; 2];

    for i in 0..g.goals.len() {
        let mut paths = vec![];
        g.walk(i, 0, 16, 0, false, top, &mut paths);
        for (w, n, b) in paths {
            count[n][b as usize] += 1;
            let mut a = ([0u8; 12], [0u8; 12]);
            for k in 0..12 {
                a.0[k] = k as u8;
                a.1[k] = k as u8;
            }
            for l in 0..n {
                a = step(a, g.moves[((w >> (4 * l)) & 15) as usize]);
            }
            for &q in &g.goals[i] {
                let initial = s.cfgs[s.pat.cfg[q as usize] as usize];
                let q1 = g.exact[&step(initial, a)];
                let j = b as usize;
                totals[j] += 1;
                take(q, n as u16, q1, w, b);
            }
        }
    }
    for n in 2..=top {
        println!("length {n} near {} far {}", count[n][0], count[n][1]);
    }
    for (j, name) in ["near", "far"].iter().enumerate() {
        println!("{name} lifted {}", totals[j]);
    }
    eprintln!("finished {:?}", start.elapsed());
}

pub fn export(top: usize) {
    let mut files = ["near", "far"]
        .map(|name| BufWriter::new(std::fs::File::create(format!("{name}{top}.bin")).unwrap()));
    enumerate(top, |q, n, q1, w, b| {
        let f = &mut files[b as usize];
        for v in [q, n, q1, 0] {
            f.write_all(&v.to_le_bytes()).unwrap();
        }
        f.write_all(&w.to_le_bytes()).unwrap();
    });
    for mut f in files {
        f.flush().unwrap();
    }
}

fn lifts() -> (Vec<u32>, Vec<usize>, Vec<[u32; 81]>) {
    use omelettehedron::coord::triple_pieces;
    let s = space();
    let states: Vec<_> = s.pat.cfg.iter().map(|&id| s.cfgs[id as usize]).collect();
    let exact: HashMap<_, _> = states.iter().enumerate().map(|(i, &x)| (x, i)).collect();
    assert_eq!(exact.len(), 37260);
    let mut relabel = [[0u8; 12]; 81];
    for (e, row) in relabel.iter_mut().enumerate() {
        for (j, triple) in triple_pieces().iter().enumerate() {
            for i in 0..3 {
                row[triple[i] as usize] = triple[(i + e / 3usize.pow(j as u32)) % 3];
            }
        }
    }
    let mut apply = vec![[0u32; 81]; states.len()];
    let mut info = vec![NO; states.len()];
    let mut bases = Vec::new();
    for (q, &(a, b)) in states.iter().enumerate() {
        for (e, map) in relabel.iter().enumerate() {
            let p = exact[&(a, b.map(|x| map[x as usize]))];
            assert_eq!(key(states[p]), key(states[q]));
            apply[q][e] = p as u32;
        }
        if info[q] == NO {
            for (e, &p) in apply[q].iter().enumerate() {
                assert_eq!(info[p as usize], NO);
                info[p as usize] = ((bases.len() as u32) << 8) | e as u32;
            }
            bases.push(q);
        }
    }
    assert_eq!(bases.len(), 460);
    (info, bases, apply)
}

#[path = "quotient.rs"]
mod quotient;
pub use quotient::export as orbit_jumps;

/// Factor the longer jumps by the 81 cyclic renamings of A edge pieces.
/// Store one destination for each word and check all 81 lifted destinations
/// against the exact 37,260-state pattern table before writing the file.
pub fn factor(top: usize) {
    assert!(matches!(top, 7 | 8));
    let (info, bases, apply) = lifts();
    let mut jumps = vec![vec![]; 460];
    let mut checked = 0usize;
    enumerate(top, |q, n, dst, word, _| {
        if n <= 5 {
            return;
        }
        let code = info[q as usize];
        let (i, e) = ((code >> 8) as usize, (code & 255) as usize);
        if e == 0 {
            assert_eq!(q as usize, bases[i]);
            jumps[i].push((n, dst, word as u32));
        }
        let &(cost, end, w) = jumps[i].last().unwrap();
        assert_eq!(
            (cost, apply[end as usize][e], w),
            (n, dst as u32, word as u32)
        );
        checked += 1;
    });
    let n: usize = jumps.iter().map(Vec::len).sum();
    assert_eq!(checked, n * 81);
    let prior = jumps.iter().flatten().filter(|&&(len, _, _)| len <= 7).count();
    assert_eq!(prior, 5376 + 265560 + 14208 + 1700448);
    assert_eq!(n == prior, top == 7);
    assert!(n <= u32::MAX as usize);
    let name = if top == 7 { "long-jumps.bin" } else { "eight-jumps.bin" };
    let mut f = BufWriter::new(std::fs::File::create(name).unwrap());
    let mut put = |x: u32| f.write_all(&x.to_le_bytes()).unwrap();
    put(0x46544f30 + top as u32);
    put(n as u32);
    for code in info {
        put(code);
    }
    for row in apply {
        for q in row {
            put(q);
        }
    }
    let mut pos = 0;
    for row in &jumps {
        put(pos);
        pos += row.len() as u32;
    }
    put(pos);
    for mut row in jumps {
        row.sort_unstable();
        for (cost, end, word) in row {
            put(((cost as u32) << 16) | end as u32);
            put(word);
        }
    }
    f.flush().unwrap();
    println!("compressed jumps {n} lifted and checked {checked}");
}
