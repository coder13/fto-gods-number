// Positive witnesses only, even when a run returns no short word.
// One resident worker, no upper-bound words, no earlier incumbents.
use omelettehedron::{
    cube::{Cube,MoveSet},
    notation::{Frame,apply_physical,is_solved_physical,format_moves},
    search::{solve,Limits,Report},
    tables::{AeSym,Tables},
};
use std::{io::{self,BufRead,Write},path::Path,time::Duration};

fn main() {
    let args:Vec<_> = std::env::args().collect();
    assert_eq!(args.len(),3,"probe TABLES MILLIS");
    let ms:u64 = args[2].parse().unwrap();
    assert!(ms>0);
    rayon::ThreadPoolBuilder::new().num_threads(1).build_global().unwrap();
    let tables = Tables::load(Path::new(&args[1]),AeSym::new(true),MoveSet::FACE,false).unwrap();
    let limits=Limits{max_length:Some(23),time:Some(Duration::from_millis(ms)),..Limits::default()};
    let mut out=io::stdout().lock();
    writeln!(out,"ready").unwrap();
    out.flush().unwrap();
    for line in io::stdin().lock().lines() {
        let raw=line.unwrap();
        let digits:[u8;72]=raw.as_bytes().try_into().unwrap();
        assert!(digits.iter().all(|x|(b'0'..=b'7').contains(x)));
        let stickers=digits.map(|x|x-b'0');
        let t=Cube::from_stickers(&stickers).unwrap();
        assert_eq!(t.to_stickers(),stickers);
        assert_eq!((t.cp[0],t.co[0]),(0,0));
        let r=solve(&tables,t,Frame::identity(),&limits,Report::Quiet);
        let word=match r.solution {
            Some(w) => {
                assert!(is_solved_physical(&apply_physical(&stickers,&w)));
                assert_eq!(r.length,Some(w.len()));
                format_moves(&w)
            },
            None=>String::new(),
        };
        writeln!(out,"{raw}\t{:.9}\t{}\t{}\t{}\t{}\t{}",r.elapsed,r.nodes,r.leaves,
                r.solutions_found,r.optimal,word).unwrap();
        out.flush().unwrap();
    }
}
