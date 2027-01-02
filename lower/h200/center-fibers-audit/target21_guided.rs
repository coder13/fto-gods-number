// Positive-only helper for the depth-21 family search. Input is one
// fixed-frame 72-sticker position per line. Empty output words mean
// "unknown", never exclusion. Keep the pruning tables resident.
use omelettehedron::{
    cube::{Cube, MoveSet},
    geometry::{rotation_group, face_of_normal, mat_vec, FACES},
    notation::{apply_physical, format_moves, is_solved_physical, Frame},
    progress::{Bound, Watch},
    search::{solve_watched, Limits, Report},
    tables::{AeSym, Tables},
};
use std::{
    io::{self, BufRead, Write},
    path::Path,
    sync::{
        atomic::{AtomicBool, AtomicUsize, Ordering},
        mpsc::sync_channel,
        Arc,
    },
    time::Duration,
};

fn main() {
    let args: Vec<_> = std::env::args().collect();
    assert_eq!(
        args.len(),
        4,
        "target-cpu TABLES|--in-memory THREADS MILLISECONDS"
    );
    let root = Path::new(&args[1]);
    let threads: usize = args[2].parse().unwrap();
    let ms: u64 = args[3].parse().unwrap();
    assert!(threads > 0 && ms > 0);
    rayon::ThreadPoolBuilder::new()
        .num_threads(threads)
        .build_global()
        .unwrap();
    // The Linux worker prepares its own tables while the GPU runs. No table
    // download, disk cache or preinstalled Rust toolchain is needed there.
    let tables = if args[1] == "--in-memory" {
        Tables::generate(AeSym::new(true), MoveSet::FACE, false)
    } else {
        for name in ["ae-sym288-chiral.prun", "cb-sym24.prun"] {
            assert!(root.join(name).is_file(), "missing {name}");
        }
        Tables::load(root, AeSym::new(true), MoveSet::FACE, false).unwrap()
    };
    let mut out = io::stdout().lock();
    writeln!(out, "ready").unwrap();
    out.flush().unwrap();
    // Keep the reader responsive if the GPU finishes a position first.
    // Each token belongs to exactly one request, even across a family switch.
    let (send, requests) = sync_channel(1);
    std::thread::spawn(move || {
        let mut token = Arc::new(AtomicBool::new(false));
        for line in io::stdin().lock().lines() {
            let raw = line.unwrap();
            if raw == "cancel" {
                token.store(true, Ordering::Relaxed);
            } else {
                token = Arc::new(AtomicBool::new(false));
                send.send((raw, token.clone())).unwrap();
            }
        }
    });
    for (request, token) in requests {
        // The host supplies 21 only for A's two-turn neighbors, conditional
        // on the recorded exhaustive depth-22 exclusion for A.
        let (raw, known) = request.split_once('\t').unwrap();
        let known: usize = known.parse().unwrap();
        assert!(known == 0 || known == 21);
        let limits = Limits {
            lower_bound: (known > 0).then_some(known),
            cancel_after: Some(Duration::from_millis(ms)),
            ..Limits::default()
        };
        let digits: [u8; 72] = raw.as_bytes().try_into().unwrap();
        assert!(digits.iter().all(|c| (b'0'..=b'7').contains(c)));
        let stickers = digits.map(|c| c - b'0');
        let original = Cube::from_stickers(&stickers).unwrap();
        assert_eq!(original.to_stickers(), stickers);
        // Relabel the colors by a proper rotation so the reference corner
        // has its fixed-corner label. Moves on positions are unchanged.
        let x = rotation_group().into_iter().find_map(|r| {
            let relabel = FACES.map(|f| face_of_normal(mat_vec(&r, f)) as u8);
            let raw = stickers.map(|c| relabel[c as usize]);
            Cube::from_stickers(&raw).filter(|c| (c.cp[0], c.co[0]) == (0, 0))
        }).expect("no fixed-corner color frame");
        let lower = AtomicUsize::new(0);
        let on_bound = |b: Bound<'_>| {
            match b {
                Bound::Lower(n) => {
                    lower.fetch_max(n, Ordering::Relaxed);
                    if n >= 22 { token.store(true, Ordering::Relaxed); }
                }
                Bound::Upper(w) if w.len() <= 21 => token.store(true, Ordering::Relaxed),
                _ => {}
            }
        };
        let watch = Watch {
            on_bound: Some(&on_bound),
            stop: Some(&token),
            ..Watch::default()
        };
        let result = solve_watched(
            &tables,
            x,
            Frame::identity(),
            &limits,
            Report::Quiet,
            &watch,
        );
        // max_length is an early-stop rule. A timeout can return a
        // longer incumbent. Do not emit that as a usable solution.
        let word = match result.solution {
            Some(sol) if !sol.is_empty() && sol.len() <= 21 => {
                assert!(is_solved_physical(&apply_physical(&stickers, &sol)));
                format_moves(&sol)
            }
            _ => String::new(),
        };
        writeln!(out, "{raw}\t{word}\t{}\t{}", lower.load(Ordering::Relaxed), result.nodes).unwrap();
        out.flush().unwrap();
    }
}
