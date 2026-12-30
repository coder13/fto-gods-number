//! Independent existence check for ORW1. Build as for audit_anchor_steps.rs.
//! replay-orbit [FILE|-] reads stdin by default. --test ROWS before FILE
//! checks a prefix only, keeping the full header. Neither mode checks
//! enumeration completeness, shortestness, search pruning or rank counts.
//! --depth 12 allows a smaller test run. --relative FILE checks all
//! relative corners and shell distances instead of reading an ORW1 stream.
use omelettehedron::{
    chen::space::space,
    coord::mset,
    cube::{defs, permute_stickers, Cube},
    geometry::{
        class_preserving_group, face_of_normal, is_a_face, mat_vec, transpose, A_FACES, B_FACES,
        FACES,
    },
};
use std::{
    collections::HashMap,
    io::{self, Read},
};

const M: usize = 369600;
const C: usize = 11520;
const N: usize = 27 * M;
type Sites = [u8; 12];
type Pattern = (Sites, Sites);

fn turn(x: Cube, p: &[usize]) -> Cube {
    Cube::from_stickers(&permute_stickers(&x.to_stickers(), p)).unwrap()
}
fn pull(a: Sites, src: Sites) -> Sites {
    src.map(|i| a[i as usize])
}
struct Motion {
    a: Sites,
    b: Sites,
    edge: Sites,
}
struct Image {
    corners: Vec<u16>,
    dest: [usize; 12],
    colour: [u8; 4],
}
struct Replay {
    moves: Vec<Motion>,
    next: Vec<[u16; 16]>,
    decode: Vec<Sites>,
    images: Vec<Image>,
    ways: HashMap<Pattern, Vec<(usize, usize, usize)>>,
}

impl Replay {
    fn new() -> Self {
        let s = space();
        let d = defs();
        let z = Cube::solved();
        let turns = s
            .pat
            .pmove
            .map(|p| d.sm.face_turn((p / 2) as usize, p % 2 == 0));
        let site = |p: usize| d.b_pos.iter().position(|&v| v == p).unwrap();

        // Gather physical centre colours and edge pieces two turns at
        // a time. Entries 256..272 handle an odd trailing move.
        let motion = |p: &[usize]| {
            let mut a = [255; 12];
            let mut b = [255; 12];
            for i in 0..12 {
                a[d.a_pos.iter().position(|&v| v == p[d.a_pos[i]]).unwrap()] = i as u8;
                b[site(p[d.b_pos[i]])] = i as u8;
            }
            Motion {
                a,
                b,
                edge: turn(z, p).ep,
            }
        };
        assert_eq!(z.ep, std::array::from_fn(|i| i as u8));
        let mut moves = Vec::new();
        for p in &turns {
            for q in &turns {
                moves.push(motion(&p.iter().map(|&i| q[i]).collect::<Vec<_>>()));
            }
        }
        moves.extend(turns.iter().map(|p| motion(p)));

        let corners: HashMap<_, _> = s
            .corners
            .states
            .iter()
            .enumerate()
            .map(|(i, &v)| (v, i as u16))
            .collect();
        assert_eq!(corners.len(), C);
        assert_eq!(corners[&(z.cp, z.co)], 0);
        let map_corners = |f: &dyn Fn(Cube) -> Cube| -> Vec<u16> {
            s.corners
                .states
                .iter()
                .map(|&(cp, co)| {
                    let y = f(Cube { cp, co, ..z });
                    corners[&(y.cp, y.co)]
                })
                .collect()
        };
        let mut next = vec![[0; 16]; C];
        for (m, p) in turns.iter().enumerate() {
            for (row, n) in next.iter_mut().zip(map_corners(&|x| turn(x, p))) {
                row[m] = n;
            }
        }
        // decode[c][i] is the solved B site carried to i by an A-only
        // walk to c. Check independence of walk on every generator arc.
        let mut decode = vec![[255; 12]; C];
        decode[0] = z.ep;
        let mut queue = vec![0];
        for j in 0..C {
            let c = queue[j];
            for m in 0..16 {
                if is_a_face((s.pat.pmove[m] / 2) as usize) {
                    let n = next[c][m] as usize;
                    let src = pull(decode[c], moves[256 + m].b);
                    if decode[n][0] == 255 {
                        decode[n] = src;
                        queue.push(n);
                    }
                    assert_eq!(decode[n], src);
                }
            }
        }
        assert_eq!(queue.len(), C);
        let group = class_preserving_group();
        assert_eq!(group.len(), 24);
        let images = group
            .iter()
            .map(|g| {
                let p = d.sm.whole(g);
                Image {
                    corners: map_corners(&|x| x.conjugate(g).unwrap()),
                    dest: d.b_pos.map(|i| site(p[i])),
                    colour: B_FACES.map(|f| {
                        B_FACES
                            .iter()
                            .position(|&h| h == face_of_normal(mat_vec(g, FACES[f])))
                            .unwrap() as u8
                    }),
                }
            })
            .collect();

        // Component IDs follow first occurrence in pattern order.
        // Construct all preimages g^-1(root * A^offset) directly.
        let mut ways = HashMap::<Pattern, Vec<_>>::new();
        let mut components = 0;
        let a = A_FACES.map(|f| d.sm.face_turn(f, true));
        for &q in &s.pat.cfg {
            let (xa, ep) = s.cfgs[q as usize];
            if ways.contains_key(&(xa, ep)) {
                continue;
            }
            assert!(components < 27);
            for offset in 0..81 {
                let mut x = Cube { xa, ep, ..z };
                let mut trits = offset;
                for p in &a {
                    for _ in 0..trits % 3 {
                        x = turn(x, p);
                    }
                    trits /= 3;
                }
                for (k, g) in group.iter().enumerate() {
                    let y = x.conjugate(&transpose(g)).unwrap();
                    let row = ways.entry((y.xa, y.ep)).or_default();
                    assert!(row.iter().all(|&(id, _, _)| id == components));
                    row.push((components, offset, k));
                }
            }
            components += 1;
        }
        assert_eq!((components, ways.len()), (27, 37260));
        Self {
            moves,
            next,
            decode,
            images,
            ways,
        }
    }

    fn relative(&self, path: &str) {
        let mut input = io::BufReader::new(std::fs::File::open(path).unwrap());
        let mut magic = [0u8; 4];
        input.read_exact(&mut magic).unwrap();
        assert_eq!(&magic, b"REL1");
        let mut sym = [0u8; 48];
        for c in 0..C {
            input.read_exact(&mut sym).unwrap();
            for (s, x) in sym.chunks_exact(2).enumerate() {
                assert_eq!(u16::from_le_bytes([x[0], x[1]]), self.images[s].corners[c]);
            }
        }
        // An A word sending a to b acts on B sites by the unique
        // permutation p with decode[a] composed with p equal to decode[b].
        let distinct: std::collections::HashSet<_> = self.decode.iter().collect();
        assert_eq!(distinct.len(), C);
        let mut row = vec![0u8; 2 * C];
        for a in 0..C {
            input.read_exact(&mut row).unwrap();
            for (b, x) in row.chunks_exact(2).enumerate() {
                let r = u16::from_le_bytes([x[0], x[1]]) as usize;
                assert_eq!(
                    pull(self.decode[a], self.decode[r]),
                    self.decode[b],
                    "relative {a} {b}"
                );
            }
        }
        // Check a one-step descent for every nonidentity entry. The
        // reverse triangle check also establishes minimality within A.
        let mut dist = vec![0u8; 81 * C];
        input.read_exact(&mut dist).unwrap();
        assert_eq!(input.read(&mut [0]).unwrap(), 0);
        assert_eq!(dist[0], 0);
        let names = space().pat.pmove;
        let mut steps = Vec::new();
        for (i, face) in A_FACES.iter().enumerate() {
            for t in 0..2 {
                let m = names
                    .iter()
                    .position(|&n| n as usize == 2 * face + t)
                    .unwrap();
                let place = 3usize.pow(i as u32);
                let edge: [usize; 81] = std::array::from_fn(|e| {
                    let old = e / place % 3;
                    e - old * place + ((old + t + 1) % 3) * place
                });
                steps.push((m, edge));
            }
        }
        for (q, &d) in dist.iter().enumerate() {
            assert!(d <= 11 && (q == 0) == (d == 0));
            let mut descends = false;
            for (m, edge) in &steps {
                let j = self.next[q / 81][*m] as usize * 81 + edge[q % 81];
                assert!(dist[j].abs_diff(d) <= 1);
                descends |= dist[j] < d;
            }
            assert!(descends || q == 0);
        }
        println!(
            "symmetries {} relative corners {} distances {} arcs {}",
            C * 24,
            C * C,
            C * 81,
            C * 81 * 8
        );
    }

    fn valid(&self, component: usize, labels: Sites, score: u32, word: u64) -> bool {
        let depth = score >> 20;
        let index = (score & 0xfffff) as usize;
        if depth > 16 || index >= 81 * C || (depth < 16 && word >> (4 * depth) != 0) {
            return false;
        }
        let z = Cube::solved();
        let (mut a, mut b, mut e, mut c) = (z.xa, z.xb, z.ep, 0usize);
        let mut left = depth;
        while left > 0 {
            let code = if left >= 2 {
                left -= 2;
                let pair = ((word >> (4 * left)) & 255) as usize;
                c = self.next[c][pair >> 4] as usize;
                c = self.next[c][pair & 15] as usize;
                pair
            } else {
                left = 0;
                let m = (word & 15) as usize;
                c = self.next[c][m] as usize;
                256 + m
            };
            let p = &self.moves[code];
            a = pull(a, p.a);
            b = pull(b, p.b);
            e = pull(e, p.edge);
        }
        let Some(ways) = self.ways.get(&(a, e)) else {
            return false;
        };
        ways.iter().any(|&(id, offset, k)| {
            let g = &self.images[k];
            let corner = index % C;
            id == component
                && offset == index / C
                && g.corners[c] as usize == corner
                && (0..12).all(|i| {
                    g.colour[b[i] as usize] == labels[self.decode[corner][g.dest[i]] as usize]
                })
        })
    }
}

fn main() {
    let mut args = std::env::args().skip(1).peekable();
    if args.peek().map(String::as_str) == Some("--relative") {
        args.next();
        let path = args.next().unwrap();
        assert!(args.next().is_none());
        Replay::new().relative(&path);
        return;
    }
    let top = if args.peek().map(String::as_str) == Some("--depth") {
        args.next();
        args.next().unwrap().parse::<u32>().unwrap()
    } else {
        16
    };
    assert!((12..=16).contains(&top));
    let test = args.peek().map(String::as_str) == Some("--test");
    let rows = if test {
        args.next();
        args.next().unwrap().parse::<usize>().unwrap()
    } else {
        N
    };
    assert!((1..=N).contains(&rows));
    let input: Box<dyn Read> = match args.next().as_deref() {
        None | Some("-") => Box::new(io::stdin().lock()),
        Some(path) => Box::new(std::fs::File::open(path).unwrap()),
    };
    assert!(args.next().is_none());
    let mut stream = io::BufReader::with_capacity(1 << 20, input);
    let mut u32le = || {
        let mut buf = [0; 4];
        stream.read_exact(&mut buf).unwrap();
        u32::from_le_bytes(buf)
    };
    assert_eq!(
        std::array::from_fn(|_| u32le()),
        [0x3157524f, N as u32, 96, top]
    );
    let verifier = Replay::new();
    let ms = mset();
    let mut count = 0u64;
    for key in 0..rows {
        let len = u32le();
        assert!(len <= 96, "key {key} len {len}");
        let labels = ms.unrank((key % M) as u32);
        let mut last = None;
        for j in 0..len {
            let score = u32le();
            let word = u32le() as u64 | ((u32le() as u64) << 32);
            assert!(
                score >> 20 <= top && last < Some(score),
                "key {key} entry {j} unordered score {score}"
            );
            assert!(
                verifier.valid(key / M, labels, score, word),
                "key {key} entry {j} score {score} word {word:016x}"
            );
            last = Some(score);
        }
        count += len as u64;
    }
    if !test {
        assert_eq!(stream.read(&mut [0]).unwrap(), 0, "trailing bytes");
    }
    println!(
        "{} depth {top} rows {rows} witnesses {count}",
        if test { "TEST prefix" } else { "ORW1 verified" }
    );
}
