//! One successful entrance per claimed hit is enough for the upper bound.
//! Replay the complete physical word from the original stickers. Do not use the
//! emitted transport tables, cached finish index, endpoint q or reported B rank.
use super::*;
use rayon::prelude::*;

pub(super) fn replay(a: &Search<'_>, file: &str) {
    let input = fs::read(file).unwrap();
    let mask = fs::read(format!("{file}.bits")).unwrap();
    assert_eq!(&input[..4], b"M31\x01");
    let n = le(&input[4..]);
    let start = 8 + 2 * (960 + 960 * 16 + N_C) + 12 * N_C;
    assert!(n > 0 && input.len() == start + 136 * n && mask.len() == 960 * n);
    let mut unique = HashSet::new();
    for row in input[start..].chunks_exact(136) {
        let x = Cube::from_stickers(row[..72].try_into().unwrap()).unwrap();
        assert_eq!(x.to_stickers(), row[..72]);
        assert!(unique.insert(Cube {
            cp: Cube::solved().cp,
            co: Cube::solved().co,
            ..x
        }));
    }
    let stats: Vec<_> = input[start..]
        .par_chunks_exact(136)
        .enumerate()
        .map(|(i, row)| {
            let mut lengths = [0usize; 32];
            let mut pending = Vec::new();
            let root = Cube::from_stickers(row[..72].try_into().unwrap()).unwrap();
            for (k, &(cp, co)) in corners().id_to_state.iter().enumerate() {
                let x = Cube { cp, co, ..root };
                let raw = x.to_stickers();
                let flags = mask[960 * i + k];
                assert!(flags < 16);
                if flags == 0 {
                    pending.push(raw);
                    continue;
                }
                let j = flags.trailing_zeros() as usize;
                let d = 9 + j / 2;
                let off = 72 + 16 * j + 8;
                let code = u64::from_le_bytes(row[off..off + 8].try_into().unwrap());
                assert_eq!(code >> (4 * d), 0);
                let mut word: Vec<_> = (0..d).map(|k| ((code >> (4 * k)) & 15) as usize).collect();
                let from = if j & 1 == 0 {
                    x
                } else {
                    x.conjugate(&SWAP_AB).unwrap()
                };
                let z = from.apply_seq(&word);
                word.extend(a.finish(z, 31 - d).expect("claimed hit without witness"));
                if j & 1 != 0 {
                    for m in &mut word {
                        *m = conjugate_move(*m, &transpose(&SWAP_AB));
                    }
                }
                let physical = solution_to_physical(Frame::identity(), &word, false);
                assert!(
                    physical.len() <= 31 && is_solved_physical(&apply_physical(&raw, &physical))
                );
                lengths[physical.len()] += 1;
            }
            assert_eq!(lengths.iter().sum::<usize>() + pending.len(), 960);
            (lengths, pending)
        })
        .collect();
    let mut out = BufWriter::new(io::stdout().lock());
    let mut totals = [0usize; 32];
    let mut left = 0;
    for (lengths, pending) in stats {
        for (s, x) in totals.iter_mut().zip(lengths) {
            *s += x;
        }
        for raw in pending {
            out.write_all(&raw.map(|v| v + b'0')).unwrap();
            out.write_all(b"\n").unwrap();
            left += 1;
        }
    }
    out.flush().unwrap();
    let verified = totals.iter().sum::<usize>();
    assert_eq!(verified + left, 960 * n);
    eprintln!("mixed31 bases {n} verified {verified} remaining {left} lengths {totals:?}");
}
