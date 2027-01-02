// Existing medium-tier AE. Batch the same 16 child moves as pair_probe.
// Parent distance initialization and input conversion are outside the timer.
use omelettehedron::{
    cube::{conjugate_move, Cube, MoveSet, SWAP_AB},
    fast::{fast, masks, FastTables, Fc},
    notation::{parse_moves, Frame},
    tables::{AeIndex, AeSym, Tables},
};
use std::{fs, hint::black_box, path::Path, time::Instant};

type Parent = [(Fc, u8); 2];
type Scores = [[u8; 2]; 16];

fn probe<const N: usize>(
    t: &Tables<AeSym>,
    f: &FastTables,
    moves: &[[usize; 16]; 2],
    parents: &[Parent],
    out: &mut [Scores],
) {
    for (parent, scores) in parents.iter().zip(out.iter_mut()) {
        let mut keys = [[0; 16]; N];
        for s in 0..N {
            let x = &parent[s].0;
            let mask = masks(&x.e);
            let fw = f.flip_word(&mask);
            let ys: [Fc; 16] = std::array::from_fn(|m| f.apply_w(x, fw, moves[s][m]));
            t.ae_ix
                .index_batch_fast_pf::<16>(f, &ys, &mut keys[s], &t.ae.data);
        }
        for m in 0..16 {
            for s in 0..N {
                scores[m][s] = t.ae_ix.value(&t.ae, parent[s].1, keys[s][m]);
            }
        }
    }
}

fn time<const N: usize>(
    t: &Tables<AeSym>,
    f: &FastTables,
    moves: &[[usize; 16]; 2],
    parents: &[Parent],
    out: &mut [Scores],
) {
    let mut times = vec![];
    let mut control = 0;
    for r in 0..8 {
        let start = Instant::now();
        probe::<N>(t, f, moves, black_box(parents), out);
        let ns = start.elapsed().as_secs_f64() * 1e9 / (parents.len() * 16) as f64;
        let c: u64 = out.iter().flatten().flatten().map(|&x| u64::from(x)).sum();
        if r > 0 {
            times.push(ns);
            assert_eq!(control, c);
        }
        control = c;
    }
    times.sort_by(f64::total_cmp);
    println!(
        "cost {N} {:.5} {:.5} {:.5} {control}",
        times[3], times[0], times[6]
    );
}

fn main() {
    let args: Vec<_> = std::env::args().collect();
    assert_eq!(args.len(), 4, "ae_probe TABLE_DIR PARENTS OUTPUT");
    let start = Instant::now();
    rayon::ThreadPoolBuilder::new()
        .num_threads(1)
        .build_global()
        .unwrap();
    let dir = Path::new(&args[1]);
    for name in ["ae-sym288-chiral.prun", "cb-sym24.prun"] {
        assert!(dir.join(name).is_file());
    }
    let t = Tables::load(dir, AeSym::new(true), MoveSet::FACE, false).unwrap();
    let f = fast();
    println!(
        "setup {:.5} {} {}",
        start.elapsed().as_secs_f64(),
        t.ae.bytes(),
        t.ae.hist.len() - 1
    );
    let file = fs::read(&args[2]).unwrap();
    let mut data = file.splitn(2, |x| *x == b'\n');
    let native = parse_moves(std::str::from_utf8(data.next().unwrap()).unwrap()).unwrap();
    let raw = data.next().unwrap();
    assert_eq!(native.len(), 16);
    let ma: [usize; 16] = std::array::from_fn(|i| Frame::identity().to_internal(native[i]).0);
    let mb = ma.map(|m| conjugate_move(m, &SWAP_AB));
    let moves = [ma, mb];
    let mut parents = vec![];
    assert!(!raw.is_empty() && raw.len() % 72 == 0);
    for r in raw.chunks_exact(72) {
        let c = Cube::from_stickers(r.try_into().unwrap()).unwrap();
        assert_eq!(c.to_stickers(), r);
        let b = c.conjugate(&SWAP_AB).unwrap();
        parents.push([c, b].map(|u| {
            let x = f.of(&u);
            (x, t.exact_fast(&x).0)
        }));
    }
    println!("parents {}", parents.len());
    let mut scores = vec![[[0; 2]; 16]; parents.len()];
    time::<1>(&t, f, &moves, &parents, &mut scores);
    time::<2>(&t, f, &moves, &parents, &mut scores);
    for (p, scores) in parents.iter().zip(scores.iter()).step_by(127) {
        for m in 0..16 {
            for s in 0..2 {
                let x = &p[s].0;
                let y = f.apply(x, &masks(&x.e), moves[s][m]);
                assert_eq!(t.exact_fast(&y).0, scores[m][s]);
            }
        }
    }
    fs::write(&args[3], scores.as_flattened().as_flattened()).unwrap();
}
