// Quotient noncorner bases under the 48 colour symmetries. Retain all
// twelve orientations of each representative, since a colour change can
// require a corner-dependent rotation to restore the reference corner.
use omelettehedron::{
    coord::corners,
    cube::{defs, Cube},
    geometry::{face_of_normal, mat_mul, mat_vec, octahedral_group, rotation_group, FACES},
};
use std::{
    collections::{BTreeSet, HashSet},
    fs,
    io::{BufWriter, Write},
};

mod fold_join;
type State = [u8; 72];
struct Motion {
    col: [u8; 8],
    pos: Vec<usize>,
}
impl Motion {
    fn apply(&self, s: &State) -> State {
        let mut t = [0; 72];
        for i in 0..72 {
            t[self.pos[i]] = self.col[s[i] as usize];
        }
        t
    }
}
fn fixed(t: &State) -> bool {
    defs().corner_slots[0]
        .iter()
        .all(|&j| t[j] == (j / 9) as u8)
}
fn base(mut s: State) -> State {
    for &j in defs().corner_slots.iter().flatten() {
        s[j] = (j / 9) as u8;
    }
    s
}
fn parse(line: &str) -> State {
    assert!(line.bytes().all(|c| (b'0'..=b'7').contains(&c)));
    let s: State = line.as_bytes().try_into().unwrap();
    s.map(|c| c - b'0')
}
fn main() {
    let args: Vec<_> = std::env::args().collect();
    let ops: Vec<_> = octahedral_group()
        .iter()
        .flat_map(|g| {
            let col = FACES.map(|v| face_of_normal(mat_vec(g, v)) as u8);
            rotation_group().into_iter().map(move |r| Motion {
                col,
                pos: defs().sm.whole(&mat_mul(&r, g)),
            })
        })
        .collect();
    assert_eq!(ops.len(), 576);
    // Check that each colour change admits exactly one frame on every
    // possible fixed corner state, independent of the other pieces.
    let tips: HashSet<_> = corners()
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
    assert_eq!(tips.len(), 960);
    let only_tips = |mut y: State| {
        let mut out = Cube::solved().to_stickers();
        for &j in defs().corner_slots.iter().flatten() {
            std::mem::swap(&mut out[j], &mut y[j]);
        }
        out
    };
    for (i, group) in ops.chunks_exact(12).enumerate() {
        let mut mapped = HashSet::new();
        for tip in &tips {
            let mut choices = group.iter().map(|g| g.apply(tip)).filter(fixed);
            let y = choices.next().unwrap();
            assert!(choices.next().is_none() && mapped.insert(only_tips(y)));
        }
        assert!(mapped == tips);
        if i == 0 {
            assert!(group.iter().all(|g| g.col == [0, 1, 2, 3, 4, 5, 6, 7]));
        }
    }
    let mut out = BTreeSet::new();
    if matches!(args[1].as_str(), "join" | "reps") {
        return fold_join::run(&args, &ops);
    }
    let input = fs::read_to_string(&args[2]).unwrap();
    match args[1].as_str() {
        "expand" => {
            let mut n = 0;
            for line in input.lines() {
                let s = parse(line);
                assert!(fixed(&s));
                let mut count = 0;
                for g in &ops {
                    let y = g.apply(&s);
                    if fixed(&y) {
                        out.insert(y);
                        count += 1;
                    }
                }
                assert_eq!(count, 48);
                n += 1;
            }
            eprintln!("residual rows {n} expanded {}", out.len());
        }
        "bases" => {
            // Keep the old direct d11,d11 set intact for transfer.rs.
            let skip: HashSet<_> = fs::read_to_string(&args[3])
                .unwrap()
                .lines()
                .map(parse)
                .collect();
            assert_eq!(skip.len(), 144);
            let mut pending = HashSet::new();
            for line in input.lines() {
                let s = parse(line);
                assert_eq!(s, base(s));
                assert!(pending.insert(s));
            }
            let n = pending.len();
            for &s in &skip {
                assert!(pending.remove(&s));
                out.insert(s);
            }
            let mut reps = 0;
            for line in input.lines() {
                let s = parse(line);
                if !pending.contains(&s) {
                    continue;
                }
                let mut orbit = HashSet::new();
                for (i, g) in ops.iter().enumerate() {
                    let y = base(g.apply(&s));
                    if orbit.insert(y) {
                        assert!(pending.remove(&y));
                    }
                    if i < 12 {
                        out.insert(y);
                    }
                }
                assert!(orbit.contains(&s) && 576 % orbit.len() == 0);
                reps += 1;
            }
            assert!(pending.is_empty());
            eprintln!(
                "bases {n} direct {} remaining orbits {reps} retained {}",
                skip.len(),
                out.len()
            );
        }
        _ => panic!("fold bases SOURCE DIRECT | fold expand RESIDUAL"),
    }
    let mut dst = BufWriter::new(std::io::stdout().lock());
    for t in out {
        dst.write_all(&t.map(|x| b'0' + x)).unwrap();
        dst.write_all(b"\n").unwrap();
    }
    dst.flush().unwrap();
}
