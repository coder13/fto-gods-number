// Export AeSym's centre classes and exact tie-breaking without building edge tables.
use omelettehedron::{
    coord::mset,
    cube::Cube,
    geometry::A_FACES,
    notation::{apply_physical, PhysMove},
    sym::{syms, AClasses},
};

fn main() {
    let s = syms();
    let classes = AClasses::new(&s.pairs);
    assert_eq!(classes.rep.len(), 1396);
    assert_eq!(s.pairs.len(), 288);
    println!("{A_FACES:?}");
    for &(g, t) in &s.pairs {
        println!("{:?} {:?}", s.a_pos[t as usize], s.a_col[g as usize]);
    }
    for rank in classes.rep {
        let raw = Cube {
            xa: mset().unrank(rank),
            ..Cube::solved()
        }
        .to_stickers();
        for v in raw {
            print!("{v}");
        }
        // Export physical face turns. The Python side reindexes these in Lean order.
        for m in 0..16 {
            let moved = apply_physical(&raw, &[PhysMove::face(m % 8, m < 8)]);
            let xa = Cube::from_stickers(&moved).unwrap().xa;
            print!(" {}", classes.sym[mset().rank(&xa) as usize]);
        }
        println!();
    }
}
