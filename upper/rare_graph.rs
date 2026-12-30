// Decode the fifteen low15 exceptions for rare_graph.py, using the lift from uniform.rs.
use omelettehedron::{
    coord::{mset, triple_pieces, Coords},
    cube::Cube,
    tables::{AeIndex, AeSym},
};

fn main() {
    let ix = AeSym::new(true);
    for slot in [
        707723398, 1159230929, 1854213833, 2484028151, 3335326915, 3351820003, 3356516295,
        4116073393, 4116073398, 4116649905, 4116649910, 4117684259, 4117684260, 4124792515,
        4127581811,
    ] {
        let (xa, e, bb) = ix.decode(slot);
        let tp = triple_pieces();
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
        println!(
            "{slot} {}",
            x.to_stickers()
                .iter()
                .map(u8::to_string)
                .collect::<String>()
        );
    }
}
