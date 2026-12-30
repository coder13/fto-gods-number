//! Cross-check every rank-ten start in the solver's coordinates against
//! the native projected representative. No solver search or rank is used.
//! Build like audit_lift.rs and run from data/upper after audit_lift.py.
#[allow(dead_code)]
mod route_audit;
use omelettehedron::{
    coord::{mset, triple_pieces, Coords},
    cube::Cube,
    tables::{AeIndex, AeSym},
};
use route_audit::Chart;
use std::fs;

fn main() {
    let actions = fs::read("lift-actions.bin").unwrap();
    let order = &actions[..24];
    let edges = &actions[24..36];
    let colours = &actions[36..40];
    let chart = Chart::new();
    let ix = AeSym::new(true);
    let tp = triple_pieces();
    let data = fs::read("mask0.bin").unwrap();
    assert_eq!(data.len(), 5 * 25_085_166);
    let mut prev = None;
    let mut count = [0u64; 81];
    for row in data.chunks_exact(5) {
        let slot = u32::from_le_bytes(row[..4].try_into().unwrap()) as usize;
        assert!(prev.is_none_or(|v| v < slot));
        prev = Some(slot);
        let native = chart.start(slot);
        let (xa, e, bb) = ix.decode(slot);
        let labels = mset().unrank(e);
        let mut j = [0; 4];
        let ep = std::array::from_fn(|p| {
            let h = labels[p] as usize;
            let v = tp[h][j[h]];
            j[h] = (j[h] + 1 + ((bb >> h) & 1) as usize) % 3;
            v
        });
        let x = Cube {
            ep,
            xa: mset().unrank(xa),
            ..Cube::solved()
        };
        assert_eq!(ix.index(&Coords::of(&x)), slot);
        for i in 0..12 {
            assert_eq!(
                native[order[12 + i] as usize],
                colours[x.xa[i] as usize],
                "centre {slot}"
            );
        }
        // For each triple accept exactly one of its three cycles. A reversal
        // or moving an edge between triples must fail even if the colours fit.
        let mut index = 0;
        for triple in tp {
            let mut ways = 0;
            for d in 0..3 {
                if (0..3).all(|k| {
                    let i = ep.iter().position(|&v| v == triple[k]).unwrap();
                    native[order[i] as usize] == edges[triple[(k + d) % 3] as usize]
                }) {
                    ways += 1;
                    index = 3 * index + d;
                }
            }
            assert_eq!(ways, 1, "edge {slot}");
        }
        count[index] += 1;
    }
    assert_eq!(count.iter().sum::<u64>(), 25_085_166);
    println!(
        "rank-ten starts 25085166 centres matched, edge cycles matched, identical {} translated {}",
        count[0],
        25_085_166 - count[0]
    );
}
