// Shared constants for the CUDA one-anchor search. All words are little-endian u32.
use super::*;
use std::io::Write;
pub(super) fn write() {
    let s = space();
    let g = Group::new(s);
    let t = Tables::new(s);
    let canon = tree(s, &g, t.is_b);
    assert_eq!(canon.len(), N_H);
    let mut f = std::io::BufWriter::new(std::fs::File::create("anchors.bin").unwrap());
    let mut put = |x: u32| f.write_all(&x.to_le_bytes()).unwrap();
    put(0x414e4331);
    put(t.is_b as u32);
    put(pack(Cube::solved().xb) as u32);
    for k in 0..24 {
        for &m in &t.rename[k] {
            put(m as u32);
        }
    }
    assert_eq!(t.orbits.len(), 27);
    for o in &t.orbits {
        put(o.weight as u32);
        for &l in &o.labels {
            put(l as u32);
        }
    }
    for k in 0..12 {
        for e in 0..N_E {
            put((0..N_C).filter(|c| g.dist[c * N_E + e] <= k).count() as u32);
        }
    }
    for q in 0..N_Q {
        let (i, ways) = &t.norm[q];
        put((*i as u32) << 8 | ways.len() as u32);
        for j in 0..24 {
            put(ways.get(j).map_or(0, |&(k, e)| (k as u32) * 256 + e as u32));
        }
        for &can in &t.can[q] {
            put(can as u32);
        }
        for m in 0..16 {
            let dest = s.pat.next[q][m] as usize;
            put(if dest == NO as usize {
                u32::MAX
            } else {
                (dest as u32) | ((t.can[dest][m] as u32) << 16)
            });
        }
    }
    for c in 0..N_C {
        for m in 0..16 {
            let Cycle(a, b, d) = g.cycles[c][m];
            put(s.corners.next[c][m] as u32
                | ((a as u32) << 16)
                | ((b as u32) << 21)
                | ((d as u32) << 26));
        }
    }
    for n in &canon {
        assert_eq!(n.allowed & !t.is_b, n.branches);
        put(n.first);
        put(n.allowed as u32);
    }
    assert_eq!(t.rank.len(), 1 << 24);
    for &x in &t.rank {
        put(x);
    }
    for s in &t.sym_b {
        for &x in s {
            put(x);
        }
    }
    f.flush().unwrap();

    // The multi-anchor test uses the same relative corner product as the
    // CPU intersection. Keep this extra input separate for low-memory runs.
    let mut r = std::io::BufWriter::new(std::fs::File::create("relative.bin").unwrap());
    r.write_all(b"REL1").unwrap();
    for c in 0..N_C {
        for k in 0..24 {
            r.write_all(&s.corners.sym[c][k].to_le_bytes()).unwrap();
        }
    }
    let rel = Relative::new(s);
    for a in 0..N_C {
        for b in 0..N_C {
            r.write_all(&(rel.corner(a, b) as u16).to_le_bytes())
                .unwrap();
        }
    }
    r.write_all(&g.dist).unwrap();
    r.flush().unwrap();
}
