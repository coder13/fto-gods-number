// Produce a physical word solving a 72-sticker example in Omelettehedron order.
use omelettehedron::{
    cube::{Cube, MoveSet},
    notation::{apply_physical, format_moves, is_solved_physical, Frame},
    search::{solve, Limits, Report},
    tables::{AeSym, Tables},
};
// Test either checkerboard for membership in the 27 terminal classes.
// Inputs are one scramble per line in the physical convention. An optional
// trailing rotation can be omitted since the target includes every frame.
fn labels() {
    use omelettehedron::{
        chen::relaxed::relaxed_targets,
        coord::Coords,
        cube::SWAP_AB,
        notation::{parse_moves, scramble_to_cube},
        tables::AeIndex,
    };
    let ix = AeSym::new(true);
    let t = relaxed_targets(&ix);
    assert_eq!(t.len(), 27);
    for line in std::io::stdin().lines() {
        let line = line.unwrap();
        let x = if line.len() == 72 && line.bytes().all(|b| (b'0'..=b'7').contains(&b)) {
            let raw: [u8; 72] = line
                .bytes()
                .map(|b| b - b'0')
                .collect::<Vec<_>>()
                .try_into()
                .unwrap();
            Cube::from_stickers(&raw).unwrap()
        } else {
            let moves = parse_moves(&line).unwrap();
            scramble_to_cube(&moves).0
        };
        let y = x.conjugate(&SWAP_AB).unwrap();
        let pair = [x, y].map(|s| {
            let k = ix.index(&Coords::of(&s));
            t.binary_search(&k).ok()
        });
        let raw: String = x.to_stickers().iter().map(|c| (c + b'0') as char).collect();
        println!("{raw} A {:?} B {:?}", pair[0], pair[1]);
    }
}

fn main() {
    let raw = std::env::args().nth(1).unwrap();
    if raw == "--labels" {
        return labels();
    }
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
