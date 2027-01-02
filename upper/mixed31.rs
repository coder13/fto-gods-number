//! Compact, checked query generator for the H200 mixed finish experiment.
//! Only the two *first* shortest routes in each family are tested, one per side.
//! A route is shared by the entire fibre of 960 fixed corners.
use super::*;
use omelettehedron::{
    chen::{p2bfs::solve::Views, tables::P2},
    cube::SWAP_AB,
};
use std::{fs, io};

fn rank(ix: &AeSym, table: &[u8], c: &Coords) -> u8 {
    let i = ix.index(c);
    (table[i / 2] >> (4 * (i % 2))) & 15
}
fn first(ix: &AeSym, table: &[u8], mut x: Cube, depth: u8) -> Option<(Cube, Vec<usize>)> {
    let d = rank(ix, table, &Coords::of(&x));
    assert!((depth..=11).contains(&d));
    if d != depth {
        return None;
    }
    let mut word = Vec::new();
    for left in (1..=d).rev() {
        let c = Coords::of(&x);
        let m = (0..16)
            .find(|&m| rank(ix, table, &move_tables().apply(&c, m)) + 1 == left)
            .unwrap();
        word.push(m);
        x = x.apply(m);
    }
    assert_eq!(rank(ix, table, &Coords::of(&x)), 0);
    Some((x, word))
}

pub(super) fn export() {
    let args: Vec<_> = std::env::args().collect();
    assert_eq!(
        args.len(),
        6,
        "uniform --mixed31 ranks.bin short.bin starts.tsv out.m31"
    );
    let ix = AeSym::new(true);
    let ranks = [fs::read(&args[2]).unwrap(), fs::read(&args[3]).unwrap()];
    assert!(ranks.iter().all(|x| x.len() * 2 == ix.size()));
    let s = space();
    let inv = corner_inverse(s);
    let views = Views::new();
    let swap: Vec<u16> = corners()
        .id_to_state
        .iter()
        .map(|&(cp, co)| {
            let z = Cube {
                cp,
                co,
                ..Cube::solved()
            }
            .conjugate(&SWAP_AB)
            .unwrap();
            corners().id(&z) as u16
        })
        .collect();
    assert_eq!(swap.iter().collect::<HashSet<_>>().len(), 960);
    let rows = fs::read_to_string(&args[4]).unwrap();
    let n = u32::try_from(rows.lines().count()).unwrap();
    assert!(n > 0);
    let mut out = BufWriter::new(File::create_new(&args[5]).unwrap());
    let emit =
        |out: &mut BufWriter<File>, x: u16| -> io::Result<()> { out.write_all(&x.to_le_bytes()) };
    out.write_all(b"M31\x01").unwrap();
    out.write_all(&n.to_le_bytes()).unwrap();
    for &x in &swap {
        emit(&mut out, x).unwrap();
    }
    for j in 0..960 {
        for m in 0..16 {
            emit(&mut out, move_tables().c[j][m] as u16).unwrap();
        }
    }
    for k in 0..N_C {
        emit(&mut out, s.corners.of_fixed[k] as u16).unwrap();
    }
    for p in &inv {
        out.write_all(p).unwrap();
    }
    let mut totals = [0u64; 4];
    let mut bases = HashSet::new();
    for (i, line) in rows.lines().enumerate() {
        let chars: [u8; 72] = line
            .split_whitespace()
            .next()
            .unwrap()
            .as_bytes()
            .try_into()
            .unwrap();
        assert!(chars.iter().all(|x| (b'0'..=b'7').contains(x)));
        let facelets = chars.map(|v| v - b'0');
        let x = Cube::from_stickers(&facelets).unwrap();
        assert_eq!(x.to_stickers(), facelets);
        let base = Cube {
            cp: Cube::solved().cp,
            co: Cube::solved().co,
            ..x
        };
        assert!(bases.insert(base));
        let starts = [base, base.conjugate(&SWAP_AB).unwrap()];
        out.write_all(&facelets).unwrap();
        let mut valid = false;
        for j in 0..4 {
            let side = j % 2;
            let depth = 9 + (j / 2) as u8;
            let Some((z, w)) = first(&ix, &ranks[j / 2], starts[side], depth) else {
                out.write_all(&[255; 16]).unwrap();
                continue;
            };
            valid = true;
            totals[j] += 1;
            let id = s.id(&z).unwrap() as usize;
            let q = s.pat.of_cfg[id] as usize;
            let rot = s.rot[id] as usize;
            assert!(q < 37260 && rot < 12);
            let mut pad = [0u8; 16];
            pad[..12].copy_from_slice(&z.xb);
            let xb: Perm = s.pattern_xb(id as u32, &pad)[..12].try_into().unwrap();
            let code = w.iter().rev().fold(0u64, |u, &m| 16 * u + m as u64);
            emit(&mut out, q as u16).unwrap();
            emit(&mut out, rot as u16).unwrap();
            out.write_all(&(pack(xb) as u32).to_le_bytes()).unwrap();
            out.write_all(&code.to_le_bytes()).unwrap();
            // Verify the shared route with full cube moves and the P2 view,
            // at the original corner plus two other corners for each base.
            for c in [corners().id(&x) as usize, i % 960, (i * 613 + 59) % 960] {
                let (cp, co) = corners().id_to_state[c];
                let mut y = Cube { cp, co, ..base };
                let mut k = c;
                if side == 1 {
                    y = y.conjugate(&SWAP_AB).unwrap();
                    k = swap[k] as usize;
                }
                for &m in &w {
                    k = move_tables().c[k][m] as usize;
                }
                let p = views.of_p2(&P2::of(&y.apply_seq(&w)).unwrap());
                assert_eq!(
                    (p.q as usize, p.pc as usize),
                    (q, s.corners.of_fixed[rot * 960 + k] as usize)
                );
                assert_eq!(p.xb[..12], xb);
            }
        }
        assert!(valid);
    }
    out.flush().unwrap();
    println!(
        "distinct bases {n} fixed corners {} routes A9 B9 A10 B10 {:?} endpoint checks {}",
        u64::from(n) * 960,
        totals,
        3 * totals.iter().sum::<u64>()
    );
}
