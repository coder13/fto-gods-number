// A native scramble naming each target. The trip from solved stays in the
// physical target. The exported words serve as concrete names for the 27
// classes and do not assume a correspondence between table slots and Lean.
use omelettehedron::{
    chen::{
        relaxed::relaxed_targets,
        space::{space, NONE},
    },
    coord::Coords,
    cube::Cube,
    notation::{apply_physical, format_moves, scramble_to_cube, solution_to_physical, Frame},
    tables::{AeIndex, AeSym},
};
fn main() {
    let ix = AeSym::new(true);
    let targets = relaxed_targets(&ix);
    assert_eq!(targets.len(), 27);
    let s = space();
    let first = s.id(&Cube::solved()).unwrap() as usize;
    let mut parent = vec![None; s.cfgs.len()];
    let mut q = vec![first];
    let mut seen = vec![None; 27];
    let mut head = 0;
    while head < q.len() {
        let k = q[head];
        head += 1;
        let (xa, ep) = s.cfgs[k];
        let slot = ix.index(&Coords::of(&Cube {
            xa,
            ep,
            ..Cube::solved()
        }));
        let j = targets.binary_search(&slot).unwrap();
        if seen[j].is_none() {
            seen[j] = Some(k);
        }
        for (m, &dst) in s.next[k].iter().enumerate() {
            if dst == NONE {
                continue;
            }
            let i = dst as usize;
            if i != first && parent[i].is_none() {
                parent[i] = Some((k, m));
                q.push(i);
            }
        }
    }
    assert_eq!(q.len(), 447120);
    for (j, h) in seen.into_iter().enumerate() {
        let mut k = h.unwrap();
        let mut back = vec![];
        while k != first {
            let (x, m) = parent[k].unwrap();
            back.push(m);
            k = x;
        }
        back.reverse();
        let w = solution_to_physical(Frame::identity(), &back, false);
        let raw = apply_physical(&Cube::solved().to_stickers(), &w);
        let x = scramble_to_cube(&w).0;
        assert_eq!(x, Cube::solved().apply_seq(&back));
        assert_eq!(s.id(&x).map(|i| i as usize), h);
        assert_eq!(ix.index(&Coords::of(&x)), targets[j]);
        let text: String = raw.into_iter().map(|c| (c + b'0') as char).collect();
        println!("{j} {} {text} {}", targets[j], format_moves(&w));
    }
}
