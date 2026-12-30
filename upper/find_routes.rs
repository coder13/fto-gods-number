//! Find a ten-turn word for each gather by descending the first-phase PDB.
//! The independent verifier in route_audit.rs does not depend on this search.
mod route_audit;
use omelettehedron::{
    coord::{move_tables, Coords},
    prune::Table2,
    tables::{AeIndex, AeSym},
};
use route_audit::{Chart, Plan};
use std::{fs, io::Write, path::Path, thread, time::Instant};

struct Search {
    chart: Chart,
    ix: AeSym,
    db: Table2,
}

struct Wanted<'a> {
    ds: &'a [[u8; 12]],
    start: [u8; 24],
    short: bool,
    found: u32,
    need: u32,
    words: [u64; 32],
}

impl Search {
    fn descend(&self, x: Coords, d: usize, w: u64, v: &mut Wanted) {
        let table = move_tables();
        let next: [Coords; 16] = std::array::from_fn(|m| table.apply(&x, m));
        let mut indices = [0; 16];
        self.ix.index_batch(&next, &mut indices);
        let distances = indices.map(|j| self.db.get(j));
        for m in 0..16 {
            if distances[m] != ((d - 1) % 3) as u8 {
                continue;
            }
            let word = (w << 4) | m as u64;
            if d == 1 {
                let motion = self.chart.word(word);
                let g = motion.gather();
                if let Some(i) = v.ds.iter().position(|&a| a == g) {
                    if v.found >> i & 1 == 0 && self.chart.reaches(&v.start, &motion, v.short) {
                        v.words[i] = word;
                        v.found |= 1 << i;
                    }
                }
            } else {
                self.descend(next[m], d - 1, word, v)
            }
            if v.found == v.need {
                break;
            }
        }
    }

    fn row(&self, slot: usize, ds: &[[u8; 12]], short: bool, out: &mut Vec<u8>) {
        if ds.is_empty() {
            return;
        }
        let (a, e, ebits) = self.ix.decode(slot);
        let x = Coords {
            a,
            e,
            ebits,
            c: 0,
            b: 0,
        };
        assert_eq!(self.ix.index(&x), slot);
        let mut v = Wanted {
            ds,
            start: self.chart.start(slot),
            short,
            found: 0,
            need: u32::MAX >> (32 - ds.len()),
            words: [0; 32],
        };
        self.descend(x, 10, 0, &mut v);
        assert_eq!(v.found, v.need, "missing witness for slot {slot}");
        for w in &v.words[..ds.len()] {
            out.extend_from_slice(&w.to_be_bytes()[3..])
        }
    }

    fn find(&self, p: &Plan, threads: usize) -> Vec<u8> {
        thread::scope(|s| {
            let jobs: Vec<_> = p
                .rows
                .chunks(p.rows.len().div_ceil(threads))
                .map(|chunk| {
                    s.spawn(move || {
                        let mut out = Vec::new();
                        for (slot, ds) in chunk {
                            self.row(*slot, ds, p.short, &mut out)
                        }
                        out
                    })
                })
                .collect();
            jobs.into_iter().flat_map(|j| j.join().unwrap()).collect()
        })
    }
}

fn main() {
    let mut args = std::env::args().skip(1);
    let threads = args.next().unwrap().parse::<usize>().unwrap();
    assert!(threads > 0);
    let files: Vec<_> = args.collect();
    assert!(!files.is_empty() && files.len() % 2 == 0);
    let ix = AeSym::new(true);
    let db = Table2::load(Path::new("phase1.bin"), ix.size()).unwrap();
    let s = Search {
        chart: Chart::new(),
        ix,
        db,
    };
    for a in files.chunks_exact(2) {
        let t = Instant::now();
        let p = Plan::read(&a[0]);
        let bytes = s.find(&p, threads);
        let count = s.chart.verify(&p, &bytes);
        let mut file = fs::File::create_new(&a[1]).unwrap();
        file.write_all(&bytes).unwrap();
        println!(
            "{} slots {} routes {count} elapsed {:?}",
            a[0],
            p.rows.len(),
            t.elapsed()
        );
    }
}
