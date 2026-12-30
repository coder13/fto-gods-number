//! Split exact residual starts by rank on the other face class.
//! Check descent to a T representative on actual stickers as well as
//! consulting the packed ranks. A T endpoint still needs a 23-turn finish.
use omelettehedron::{
    chen::space::space,
    coord::{move_tables, Coords},
    cube::{conjugate_move, Cube, SWAP_AB},
    geometry::transpose,
    tables::{AeIndex, AeSym},
};
use std::{
    collections::HashSet,
    fs::{self, File},
    io::{BufWriter, Write},
    os::unix::fs::FileExt,
};

fn main() {
    let args = std::env::args().collect::<Vec<_>>();
    assert_eq!(args.len(), 3, "opposite input.starts output-prefix");
    let text = fs::read_to_string(&args[1]).unwrap();
    let output = |ext| BufWriter::new(File::create(format!("{}.{}", args[2], ext)).unwrap());
    let mut deep = output("starts");
    let mut weighted = output("txt");
    let mut shallow = output("shallow");
    let ix = AeSym::new(true);
    let ranks = File::open("ranks.bin").unwrap();
    assert_eq!(ix.size() as u64, 2 * ranks.metadata().unwrap().len());
    let rank = |i: usize| {
        let mut buf = [0];
        ranks.read_exact_at(&mut buf, (i / 2) as u64).unwrap();
        let v = (buf[0] >> (4 * (i % 2))) & 15;
        assert!(v <= 11);
        v
    };
    let s = space();
    let mut hist = [0usize; 12];
    let mut seen = HashSet::new();
    let mut pairs = HashSet::new();
    for line in text.lines() {
        let (slot, raw) = line.split_once(' ').unwrap();
        let slot: usize = slot.parse().unwrap();
        assert!(seen.insert(raw));
        let b: [u8; 72] = raw.as_bytes().try_into().unwrap();
        assert!(b.iter().all(|v| (b'0'..=b'7').contains(v)));
        let stickers = b.map(|v| v - b'0');
        let x = Cube::from_stickers(&stickers).unwrap();
        assert_eq!(x.to_stickers(), stickers);
        assert_eq!((x.cp[0], x.co[0]), (0, 0));
        assert_eq!(ix.index(&Coords::of(&x)), slot);
        assert_eq!(rank(slot), 10);
        let mut y = x.conjugate(&SWAP_AB).unwrap();
        let other = ix.index(&Coords::of(&y));
        let d = rank(other);
        hist[d as usize] += 1;
        if d >= 10 {
            writeln!(deep, "{}", line).unwrap();
            writeln!(weighted, "{} 1", raw).unwrap();
            pairs.insert((slot, other));
            continue;
        }
        let mut word = Vec::new();
        for k in (0..d).rev() {
            let c = Coords::of(&y);
            let m = (0..16)
                .find(|&m| rank(ix.index(&move_tables().apply(&c, m))) == k)
                .unwrap();
            y = y.apply(m);
            word.push(conjugate_move(m, &transpose(&SWAP_AB)));
        }
        assert_eq!(x.apply_seq(&word).conjugate(&SWAP_AB), Some(y));
        assert_eq!(rank(ix.index(&Coords::of(&y))), 0);
        let cfg = s.id(&y).unwrap();
        write!(shallow, "{line} {other} {cfg} {d}").unwrap();
        for m in word {
            write!(shallow, " {m}").unwrap();
        }
        writeln!(shallow).unwrap();
    }
    for f in [&mut deep, &mut weighted, &mut shallow] {
        f.flush().unwrap();
    }
    println!("starts {} opposite ranks {:?}", seen.len(), hist);
    println!(
        "descent to T {} both deep {} distinct deep slot pairs {}",
        hist[..10].iter().sum::<usize>(),
        hist[10] + hist[11],
        pairs.len()
    );
}
