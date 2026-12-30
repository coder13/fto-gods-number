// Finish same-side starts left by shape refinement. Run from data/upper.
use super::*;
use omelettehedron::cube::perm_parity;
use std::io::{BufRead, BufReader, BufWriter, Write};

const COUNTS: &str = "open-orbit9-repeat-away-counts16-96.bin";

fn parse(stickers: &str) -> Cube {
    let raw: [u8; 72] = stickers
        .as_bytes()
        .try_into()
        .expect("expected 72 stickers");
    assert!(raw.iter().all(|b| (b'0'..=b'7').contains(b)));
    let raw = raw.map(|b| b - b'0');
    let x = Cube::from_stickers(&raw).expect("invalid stickers");
    assert_eq!(x.to_stickers(), raw);
    assert_eq!((x.cp[0], x.co[0]), (0, 0));
    assert_eq!(perm_parity(&x.cp), 0);
    assert_eq!(perm_parity(&x.ep), 0);
    assert_eq!(x.co.iter().sum::<u8>() % 2, 0);
    for centres in [x.xa, x.xb] {
        for colour in 0..4 {
            assert_eq!(centres.iter().filter(|&&v| v == colour).count(), 3);
        }
    }
    x
}

pub(crate) fn run() {
    let args: Vec<_> = std::env::args().collect();
    assert_eq!(args.len(), 3, "anchors --finish FILE");
    let input = BufReader::new(fs::File::open(&args[2]).unwrap());
    let mut open = BufWriter::new(fs::File::create(format!("{}.open", args[2])).unwrap());
    let started = Instant::now();
    let s = space();
    let t = Tables::new(s);
    let inv = corner_inverse(s);
    let counts = fs::read(COUNTS).unwrap();
    assert_eq!(counts.len(), 27 * N_MSET * 16);
    let full: Vec<_> = counts
        .chunks_exact(16)
        .map(|row| {
            let n = u32::from_le_bytes(row[..4].try_into().unwrap());
            assert!(n <= N_H as u32);
            n == 0
        })
        .collect();
    let partial = partial::Partial::load(s, COUNTS, &counts);
    drop(counts);
    let ix = AeSym::new(true);
    let d = Table2::load(Path::new("phase1.bin"), ix.size()).unwrap();
    assert_eq!(d.hist.len(), 12);
    eprintln!("finish initialized in {:?}", started.elapsed());
    let mut seen = HashSet::new();
    let mut current = None;
    let (mut rows, mut misses) = (0usize, 0usize);
    for line in input.lines() {
        let line = line.unwrap();
        let (label, stickers) = line.split_once(' ').expect("expected slot stickers");
        let slot: usize = label.parse().unwrap();
        let x = parse(stickers);
        assert_eq!(ix.index(&Coords::of(&x)), slot);
        if current != Some(slot) {
            if let Some(prev) = current {
                open.flush().unwrap();
                println!("{prev} {rows} {misses}");
            }
            assert!(seen.insert(slot), "nonconsecutive slot {slot}");
            current = Some(slot);
            (rows, misses) = (0, 0);
            assert_eq!(d.get(slot), 1);
        }
        rows += 1;
        // Each move changes distance by at most one. Thus every descending
        // residue step decreases actual distance by one. Require ten such
        // moves and an actual T endpoint, even for an uncovered start.
        let mut entered = false;
        let exhausted = visit(&ix, &d, x, 10, &mut vec![], &mut |z, w| {
            assert_eq!(w.len(), 10);
            assert_eq!(x.apply_seq(w), z);
            let cfg = s.id(&z).expect("expected T entrance");
            entered = true;
            let q = s.pat.of_cfg[cfg as usize] as usize;
            let r = s.rot[cfg as usize] as usize;
            let pc = s.corners.of_fixed[r * 960 + corners().id(&z) as usize] as usize;
            let mut padded = [0; 16];
            padded[..12].copy_from_slice(&z.xb);
            let xb = s.pattern_xb(cfg, &padded)[..12].try_into().unwrap();
            let rank = t.rank[pack(perm(xb, inv[pc]))] as usize;
            let (shape, ways) = &t.norm[q];
            !ways.iter().any(|&(sym, edge)| {
                let key = shape * N_MSET + t.sym_b[sym][rank] as usize;
                full[key] || partial.covers(key, s.corners.sym[pc][sym] as usize, edge as usize)
            })
        });
        assert!(entered, "slot {slot} has no depth-ten entrance");
        if exhausted {
            misses += 1;
            writeln!(open, "{line}").unwrap();
        }
        if rows % 32768 == 0 {
            eprintln!(
                "slot {slot} rows {rows} misses {misses} elapsed {:?}",
                started.elapsed()
            );
        }
    }
    open.flush().unwrap();
    if let Some(slot) = current {
        println!("{slot} {rows} {misses}");
    }
    eprintln!("finished {} slots in {:?}", seen.len(), started.elapsed());
}
