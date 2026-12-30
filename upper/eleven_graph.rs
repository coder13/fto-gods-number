// Decode the three depth-eleven slots using the same lift as uniform.rs.
use omelettehedron::{
    coord::{mset, triple_pieces, Coords},
    cube::Cube,
    tables::{AeIndex, AeSym},
};

fn main() {
    let ix = AeSym::new(true);
    for slot in [4121835715, 4124943795, 4127405819] {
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
