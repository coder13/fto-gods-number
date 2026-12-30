// Resolve the thin end of the two-sided route histogram. This is run on the
// CPU using the original GPU mask files, joint orbit data and phase-1 table.
//
// A terminal fingerprint keeps the move effect on corners and all edge
// positions, plus the final selected centre colours. If these differ, the
// resulting fixed-corner positions differ for every legal completion of the
// source projection. Opposite-centre effects are discarded conservatively.
// Treat the two checkerboards separately even if a terminal lies in both.
use omelettehedron::{
    chen::relaxed::relaxed_targets,
    coord::{move_tables, mset, Coords, N_ECOSET},
    cube::Cube,
    prune::Table2,
    sym::{edge_syms, syms},
    tables::{AeIndex, AeSym},
};
use std::{
    collections::HashSet,
    fs,
    io::{BufReader, Read},
    path::Path,
};
const LIMIT: usize = 12;
const DIM: usize = LIMIT + 1;
const TEN: u32 = 76929280;
type Pair = (u16, u32, [u8; 12]);
struct Reach {
    endpoints: HashSet<Pair>,
    words: u64,
    bits: u32,
}
struct Search<'a> {
    ix: &'a AeSym,
    t: &'a Table2,
    goals: &'a [usize],
}
impl Search<'_> {
    fn visit(&self, x: Coords, p: Cube, d: u8, r: &mut Reach) {
        if d == 0 {
            let slot = self.ix.index(&x);
            r.bits |= 1 << self.goals.binary_search(&slot).unwrap();
            r.words += 1;
            assert_eq!(mset().rank(&p.xa), x.a);
            r.endpoints.insert((x.c, x.a, p.ep));
            return;
        }
        for m in 0..16 {
            let y = move_tables().apply(&x, m);
            if self.t.get(self.ix.index(&y)) == (d - 1) % 3 {
                self.visit(y, p.apply(m), d - 1, r);
            }
        }
    }
    fn count(&self, slot: usize, mask: u32) -> (usize, u64) {
        let (a, e, ebits) = self.ix.decode(slot);
        let mut r = Reach {
            endpoints: HashSet::new(),
            words: 0,
            bits: 0,
        };
        let p = Cube {
            xa: mset().unrank(a),
            ..Cube::solved()
        };
        let x = Coords {
            a,
            e,
            ebits,
            c: Coords::of(&p).c,
            b: 0,
        };
        self.visit(x, p, 10, &mut r);
        assert_eq!(r.bits, mask);
        assert!(r.endpoints.len() >= mask.count_ones() as usize);
        (r.endpoints.len(), r.words)
    }
}
type Counts = [[[u64; DIM]; 2]; 2];
struct Orbit {
    size: u64,
    links: [usize; 81],
    count: Counts,
}
fn main() {
    let ix = AeSym::new(true);
    let goals = relaxed_targets(&ix);
    let t = Table2::load(Path::new("phase1.bin"), ix.size()).unwrap();
    let s = Search {
        ix: &ix,
        t: &t,
        goals: &goals,
    };
    let mut file = BufReader::new(fs::File::open("joint.bin").unwrap());
    let mut read = || {
        let mut a = [0u8; 4];
        file.read_exact(&mut a).unwrap();
        u32::from_le_bytes(a)
    };
    let n = read() as usize;
    assert_eq!(n, 10568);
    let mut orbits: Vec<Orbit> = (0..n)
        .map(|_| {
            let size = read() as u64;
            let k = read();
            for _ in 0..k {
                read();
                read();
            }
            let links = std::array::from_fn(|_| read() as usize);
            Orbit {
                size,
                links,
                count: [[[0; DIM]; 2]; 2],
            }
        })
        .collect();
    assert_eq!(file.read(&mut [0]).unwrap(), 0);
    let mut oid = vec![usize::MAX; N_ECOSET];
    let mut id = 0;
    for i in 0..N_ECOSET {
        if oid[i] != usize::MAX {
            continue;
        }
        let (_, e, b) = ix.decode(i);
        let mut count = 0;
        for &(g, t) in &syms().pairs {
            let (f, h) = edge_syms().apply_e(g as usize, t as usize, e, b);
            let j = f as usize * 8 + (h & 7) as usize;
            if oid[j] == usize::MAX {
                oid[j] = id;
                count += 1;
            }
            assert_eq!(oid[j], id);
        }
        assert_eq!(orbits[id].size, count);
        id += 1;
    }
    assert_eq!(n, id);
    let mut weight = vec![0u64; ix.cls.rep.len()];
    for &c in ix.cls.sym.iter() {
        weight[(c & 65535) as usize] += 1;
    }
    let data: Vec<_> = (0..4)
        .map(|j| fs::read(format!("mask{j}.bin")).unwrap())
        .collect();
    assert_eq!(data[0].len(), 5 * 25085166);
    let mut thin = String::new();
    let mut sampled = 0;
    let mut paths = 0;
    for (k, row) in data[0].chunks_exact(5).enumerate() {
        let mask = u32::from_le_bytes([row[4], data[1][k], data[2][k], data[3][k]]);
        let z = mask.count_ones() as usize;
        assert!(z > 0);
        if z > LIMIT {
            continue;
        }
        let slot = u32::from_le_bytes(row[0..4].try_into().unwrap()) as usize;
        let (len, w) = s.count(slot, mask);
        if z == 1 {
            println!(
                "singleton {slot} label {} words {w} endpoints {len}",
                mask.trailing_zeros()
            );
        }
        let o = &mut orbits[oid[slot % N_ECOSET]];
        let v = weight[slot / N_ECOSET];
        let selected = usize::from(mask & TEN != 0);
        o.count[0][selected][z] += v;
        if len <= LIMIT {
            o.count[1][selected][len] += v;
            thin.push_str(&format!("{slot} {len}\n"));
        }
        sampled += 1;
        paths += w;
    }
    for slot in [4121835715usize, 4124943795, 4127405819] {
        let o = &mut orbits[oid[slot % N_ECOSET]];
        for j in 0..2 {
            o.count[j][0][0] += weight[slot / N_ECOSET];
        }
    }
    println!("recomputed {sampled} slots and {paths} shortest words");
    for o in &mut orbits {
        for x in o.count.iter_mut().flatten().flatten() {
            assert_eq!(*x % o.size, 0);
            *x /= o.size;
        }
    }
    let mut total: Counts = [[[0; DIM]; 2]; 2];
    for o in &orbits {
        let mut opposite: Counts = [[[0; DIM]; 2]; 2];
        for &j in &o.links {
            for m in 0..2 {
                for k in 0..2 {
                    for l in 0..DIM {
                        opposite[m][k][l] += orbits[j].count[m][k][l];
                    }
                }
            }
        }
        for m in 0..2 {
            for i in 0..2 {
                for j in 0..2 {
                    for k in 0..DIM {
                        for l in 0..DIM - k {
                            total[m][i | j][k + l] +=
                                960 * o.size * o.count[m][i][k] * opposite[m][j][l];
                        }
                    }
                }
            }
        }
    }
    let mut count = [0; 2];
    println!("pairs by_labels by_endpoints endpoints_after_direct_filter");
    for i in 0..DIM {
        let a = total[0][0][i] + total[0][1][i];
        let b = total[1][0][i] + total[1][1][i];
        println!("{i} {a} {b} {}", total[1][1][i]);
        count[0] += a;
        count[1] += b;
        assert!(count[0] >= count[1]);
    }
    assert_eq!(total[1][0][0], 138240);
    assert_eq!(count[0], 6524248320);
    assert_eq!(count[1], 2_833_920);
    fs::write("thin.txt", thin).unwrap();
}
