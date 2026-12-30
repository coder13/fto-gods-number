// Produce a physical word solving a 72-sticker example in Omelettehedron order.
use omelettehedron::{
    cube::{Cube, MoveSet},
    notation::{apply_physical, format_moves, is_solved_physical, Frame},
    search::{solve, Limits, Report},
    tables::{AeSym, Tables},
};
fn main() {
    let raw = std::env::args().nth(1).unwrap();
    assert!(raw.bytes().all(|v| (b'0'..=b'7').contains(&v)));
    let s: [u8; 72] = raw
        .bytes()
        .map(|c| c - b'0')
        .collect::<Vec<_>>()
        .try_into()
        .unwrap();
    let cube = Cube::from_stickers(&s).unwrap();
    assert_eq!((cube.cp[0], cube.co[0]), (0, 0));
    let tables = Tables::load(
        std::path::Path::new("local-tables"),
        AeSym::new(true),
        MoveSet::FACE,
        false,
    )
    .unwrap();
    let limits = Limits {
        max_length: Some(30),
        time: Some(std::time::Duration::from_secs(60)),
        ..Limits::default()
    };
    let sol = solve(&tables, cube, Frame::identity(), &limits, Report::Quiet)
        .solution
        .unwrap();
    assert!(is_solved_physical(&apply_physical(&s, &sol)));
    println!("{raw}\t{}", format_moves(&sol));
}
