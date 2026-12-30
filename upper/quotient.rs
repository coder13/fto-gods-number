// Quotient the 460 sources by the symmetries fixing solved. A lift consists
// of a conjugation on move names followed by an independent cyclic renaming
// of the four triples of edge pieces. This is a search table, not a depth bound.
use super::*;
use crate::{config_images, conjugates, N_Q};

pub fn export(top: usize) {
    assert!(matches!(top, 7..=10));
    let s = space();
    let (info, bases, apply) = lifts();
    let moves = conjugates(s);
    let images = config_images(s, &moves);
    let mut codes = vec![NO; N_Q];
    let mut reps = vec![];
    let mut multiplicities = vec![];
    for (i, &q) in bases.iter().enumerate() {
        if codes[q] != NO {
            continue;
        }
        let j = reps.len();
        reps.push((i, q));
        let mut count = 0;
        for (sym, &v) in images[q].iter().enumerate() {
            for (e, &target) in apply[v as usize].iter().enumerate() {
                let code = &mut codes[target as usize];
                if *code == NO {
                    *code = ((j as u32) << 16) | ((sym as u32) << 8) | e as u32;
                    count += 1;
                } else {
                    assert_eq!(*code >> 16, j as u32);
                }
            }
        }
        assert_eq!(count % 81, 0);
        multiplicities.push(count / 81);
    }
    assert!(codes.iter().all(|&x| x != NO));
    println!(
        "source representatives {} multiplicities {:?}",
        reps.len(),
        multiplicities
    );
    assert_eq!(multiplicities.iter().sum::<usize>(), 460);
    let graph = Graph::build(s, top);
    let mut rows = vec![];
    let mut sizes = [0usize; 11];
    let mut total = [0usize; 11];
    let states: Vec<_> = s.pat.cfg.iter().map(|&id| s.cfgs[id as usize]).collect();
    // Every edge renaming in the table is a permutation of piece labels.
    // Its action commutes with the pullback by an arbitrary word.
    for (q, row) in apply.iter().enumerate() {
        for (e, &v) in row.iter().enumerate() {
            let (a, b) = states[q];
            let (u, t) = states[v as usize];
            let mut rename = [0; 12];
            let z = states[apply[0][e] as usize].1;
            for j in 0..12 {
                rename[states[0].1[j] as usize] = z[j];
            }
            assert_eq!((a, b.map(|x| rename[x as usize])), (u, t));
        }
    }
    for (r, &(i, q)) in reps.iter().enumerate() {
        assert_eq!(info[q] >> 8, i as u32);
        assert_eq!(graph.goals[i][0], q as u16);
        let mut paths = vec![];
        graph.walk(i, 0, 16, 0, false, top, &mut paths);
        let mut row = Vec::with_capacity(paths.len());
        for (word, n, _) in paths {
            sizes[n] += 1;
            total[n] += multiplicities[r];
            if n < 6 {
                continue;
            }
            // Replay the conjugate of every stored word in every frame.
            let mut target = 0;
            for sym in 0..24 {
                let mut x = states[images[q][sym] as usize];
                for k in 0..n {
                    let m = ((word >> (4 * k)) & 15) as usize;
                    x = step(x, graph.moves[moves[sym][m]]);
                }
                let found = graph.exact[&x] as usize;
                if sym == 0 {
                    let mut y = states[q];
                    for k in 0..n {
                        y = step(y, graph.moves[((word >> (4 * k)) & 15) as usize]);
                    }
                    target = graph.exact[&y];
                }
                assert_eq!(images[target as usize][sym], found as u16);
            }
            // Preserve tuple ordering (length, endpoint, word) in eight bytes.
            assert!(word < (1u64 << (4 * n)));
            row.push((n as u64) << 56 | (target as u64) << 40 | word);
        }
        row.sort_unstable();
        rows.push(row);
        eprintln!("checked source {}/{}", r + 1, reps.len());
    }
    let len = if top < 10 { 10 } else { 11 };
    println!(
        "compressed {:?} expanded {:?}",
        &sizes[..len],
        &total[..len]
    );
    let expected = [
        0, 0, 0, 384, 1632, 56112, 270936, 1714656, 11963784, 77131176, 541459536,
    ];
    assert_eq!(&total[..=top], &expected[..=top]);
    let count = rows.iter().map(Vec::len).sum::<usize>();
    assert!(count < u32::MAX as usize);
    let mut f = BufWriter::new(std::fs::File::create(format!("orbit-jumps{top}.bin")).unwrap());
    let mut put = |v: u32| f.write_all(&v.to_le_bytes()).unwrap();
    put(0x51465430 + top as u32);
    put(count as u32);
    put(reps.len() as u32);
    for code in codes {
        put(code);
    }
    for row in apply {
        for v in row {
            put(v);
        }
    }
    for row in images {
        for v in row {
            put(v as u32);
        }
    }
    for m in &moves {
        for byte in 0..256 {
            put((m[byte & 15] + 16 * m[byte >> 4]) as u32);
        }
    }
    let mut pos = 0;
    for row in &rows {
        put(pos);
        pos += row.len() as u32;
    }
    put(pos);
    for row in rows {
        for packed in row {
            let n = packed >> 56;
            let target = (packed >> 40) & 0xffff;
            let word = packed & ((1u64 << 40) - 1);
            // Moves nine and ten occupy header bits 20..27.
            put(target as u32 | (n as u32) << 16 | ((word >> 32) as u32) << 20);
            put(word as u32);
        }
    }
    f.flush().unwrap();
    println!("stored {count} conjugates checked {}", 24 * count);
}
