//! Export a starter and descending ten-turn words. The distance table is
//! used only to find candidates. route_page.py checks the actual endpoints.
use omelettehedron::{
    coord::{move_tables, mset, triple_pieces, Coords},
    cube::Cube,
    notation::{format_moves, solution_to_physical, Frame},
    tables::{AeIndex, AeSym},
};
use std::{
    fs::File,
    io::{Read, Seek, SeekFrom},
};

fn visit(ix: &AeSym, f: &mut File, x: Cube, d: u8, prefix: u64) {
    if d == 0 {
        let ms: Vec<_> = (0..10)
            .rev()
            .map(|i| ((prefix >> (4 * i)) & 15) as usize)
            .collect();
        let physical = solution_to_physical(Frame::identity(), &ms, false);
        println!("{} {}", stickers(x), format_moves(&physical));
        return;
    }
    let coords = Coords::of(&x);
    for m in 0..16 {
        let i = ix.index(&move_tables().apply(&coords, m));
        let mut b = [0];
        f.seek(SeekFrom::Start(128 + (i / 4) as u64)).unwrap();
        f.read_exact(&mut b).unwrap();
        if (b[0] >> (2 * (i % 4))) & 3 == (d - 1) % 3 {
            visit(ix, f, x.apply(m), d - 1, 16 * prefix + m as u64)
        }
    }
}

fn stickers(x: Cube) -> String {
    x.to_stickers().iter().map(u8::to_string).collect()
}

fn main() {
    let ix = AeSym::new(true);
    let slot = std::env::args().nth(1).unwrap().parse().unwrap();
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
    println!("{slot} {}", stickers(x));
    visit(&ix, &mut File::open("phase1.bin").unwrap(), x, 10, 0);
}
