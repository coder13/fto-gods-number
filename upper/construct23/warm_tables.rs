// Build or load the solver's reusable pruning tables in a scratch directory.
use omelettehedron::{cube::MoveSet, tables::{AeSym, Tables}};
use std::path::Path;

fn main() {
    let dir = std::env::args().nth(1).expect("scratch directory");
    std::fs::create_dir_all(&dir).unwrap();
    let _tables = Tables::load(Path::new(&dir), AeSym::new(true), MoveSet::FACE, true).unwrap();
}
