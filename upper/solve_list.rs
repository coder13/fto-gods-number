// Solve the canonical representatives emitted by exceptions --enumerate.
// Durable completion record per representative. Require an absolute Unix cutoff.
use omelettehedron::{
    cube::{Cube, MoveSet},
    notation::{apply_physical, format_moves, is_solved_physical, parse_moves, Frame, PhysMove},
    search::{solve, Limits, Report},
    tables::{AeSym, Tables},
};
use std::{
    io::Write,
    sync::atomic::{AtomicUsize, Ordering},
    time::{Duration, Instant, SystemTime, UNIX_EPOCH},
};
fn secs() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap()
        .as_secs()
}
fn main() {
    let args: Vec<_> = std::env::args().collect();
    let cutoff: u64 = args[2].parse().unwrap();
    assert!(secs() + 60 < cutoff);
    let start = Instant::now();
    let t = Tables::load(
        std::path::Path::new("local-tables"),
        AeSym::new(true),
        MoveSet::FACE,
        false,
    )
    .unwrap();
    // A bounded range is convenient for tests and targeted retries. The
    // full input is still validated before taking the requested subrange.
    let data = std::fs::read_to_string(&args[1]).unwrap();
    let rows: Vec<_> = data
        .lines()
        .map(|line| line.split_once(' ').unwrap())
        .collect();
    let mode = args.get(5).map(String::as_str);
    let finish = mode == Some("--finish");
    let budget = if finish { 22 } else { 32 };
    let rescue = finish || mode == Some("--rescue");
    let (expected, weight, workers) = if rescue {
        (
            args[6].parse::<usize>().unwrap(),
            args[7].parse::<usize>().unwrap(),
            2,
        )
    } else {
        (100540, 4780800, 6)
    };
    assert!(expected > 0 && weight >= expected);
    assert_eq!(rows.len(), expected);
    assert_eq!(
        rows.iter()
            .map(|r| r.0)
            .collect::<std::collections::BTreeSet<_>>()
            .len(),
        rows.len()
    );
    assert_eq!(
        rows.iter()
            .map(|r| r.1.parse::<usize>().unwrap())
            .sum::<usize>(),
        weight
    );
    let lo: usize = args.get(3).map(|s| s.parse().unwrap()).unwrap_or(0);
    let hi: usize = args
        .get(4)
        .map(|s| s.parse().unwrap())
        .unwrap_or(rows.len());
    assert!(lo < hi && hi <= rows.len());
    let index = AtomicUsize::new(lo);
    let done = AtomicUsize::new(0);
    std::fs::create_dir_all("exception-cache").unwrap();
    std::thread::scope(|scope| {
        for _ in 0..workers {
            scope.spawn(|| {
                let one = rayon::ThreadPoolBuilder::new()
                    .num_threads(1)
                    .stack_size(8 << 20)
                    .build()
                    .unwrap();
                loop {
                    let i = index.fetch_add(1, Ordering::Relaxed);
                    if i >= hi || secs() + 15 >= cutoff {
                        break;
                    }
                    let raw = rows[i].0;
                    let s: [u8; 72] = raw
                        .bytes()
                        .map(|c| c - b'0')
                        .collect::<Vec<_>>()
                        .try_into()
                        .unwrap();
                    let name = format!("exception-cache/{raw}");
                    let sol = if let Ok(line) = std::fs::read_to_string(&name) {
                        parse_moves(&line).unwrap()
                    } else {
                        let mut found = None;
                        let initial = Cube::from_stickers(&s).unwrap();
                        let last = if finish { 16 + 16 * 14 } else { 16 };
                        let first = if args.get(8).map(String::as_str) == Some("--pairs") && finish
                        {
                            17
                        } else {
                            0
                        };
                        for trial in first..=last {
                            if secs() + 15 >= cutoff {
                                break;
                            }
                            let (mut cube, mut frame) = (initial, Frame::identity());
                            let mut word = Vec::new();
                            if trial != 0 {
                                // After the single-turn setups, try all legal
                                // two-turn prefixes in a deterministic shuffle.
                                let rank = (73 * trial + 31 * i) % (16 * 14);
                                let k = if trial <= 16 {
                                    (i + trial - 1) % 16
                                } else {
                                    rank % 16
                                };
                                let setup = PhysMove::face(k % 8, k < 8);
                                let (m, new_frame) = frame.to_internal(setup);
                                cube = cube.apply(m);
                                frame = new_frame;
                                word.push(setup);
                                if trial > 16 {
                                    let b = rank / 16;
                                    let u = b % 7 + usize::from(b % 7 >= k % 8);
                                    let second = PhysMove::face(u, b < 7);
                                    let (m, new_frame) = frame.to_internal(second);
                                    cube = cube.apply(m);
                                    frame = new_frame;
                                    word.push(second);
                                }
                            }
                            let limits = Limits {
                                max_length: Some(budget - word.len()),
                                time: Some(Duration::from_secs(
                                    if trial < 8 || (finish && trial > 16) {
                                        2
                                    } else {
                                        10
                                    },
                                )),
                                ..Limits::default()
                            };
                            if let Some(suffix) = one
                                .install(|| solve(&t, cube, frame, &limits, Report::Quiet).solution)
                            {
                                word.extend(suffix);
                                if word.len() <= budget {
                                    if trial > 0 {
                                        eprintln!("retry {i} trial {trial} success");
                                    }
                                    found = Some(word);
                                    break;
                                }
                            }
                        }
                        let Some(sol) = found else {
                            eprintln!("timeout {i}");
                            continue;
                        };
                        assert!(
                            sol.len() <= budget && is_solved_physical(&apply_physical(&s, &sol))
                        );
                        std::fs::write(format!("{name}.part"), format_moves(&sol)).unwrap();
                        std::fs::rename(format!("{name}.part"), &name).unwrap();
                        sol
                    };
                    assert!(sol.len() <= budget && is_solved_physical(&apply_physical(&s, &sol)));
                    let k = done.fetch_add(1, Ordering::Relaxed) + 1;
                    if finish || k % 250 == 0 {
                        eprintln!(
                            "{k}/{} checked in {:.1}s",
                            hi - lo,
                            start.elapsed().as_secs_f64()
                        );
                    }
                }
            });
        }
    });
    let n = done.into_inner();
    eprintln!("checked {n}/{} elapsed {:?}", hi - lo, start.elapsed());
    if n != hi - lo {
        std::process::exit(2);
    }
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for (raw, _) in &rows[lo..hi] {
        writeln!(
            out,
            "{raw}\t{}",
            std::fs::read_to_string(format!("exception-cache/{raw}")).unwrap()
        )
        .unwrap();
    }
    out.flush().unwrap();
}
