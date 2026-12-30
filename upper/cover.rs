// Exporter for the pinned Omelettehedron dependency.
// Export the class transition data and solve the sparse first six levels (0 through 5) on the CPU.
use omelettehedron::{
    chen::relaxed::relaxed_targets,
    coord::{move_tables, Coords},
    cube::MoveSet,
    sym::edge_syms,
    tables::{build_ae_with, AeIndex, AeSym},
};
use std::{
    collections::HashMap,
    io::{BufWriter, Write},
};
fn main() -> std::io::Result<()> {
    let ix = AeSym::new(true);
    let seeds = relaxed_targets(&ix);
    let mt = move_tables();
    let sy = edge_syms();
    let mut w = vec![0u32; ix.cls.rep.len()];
    for &c in ix.cls.sym.iter() {
        w[(c & 65535) as usize] += 1;
    }
    assert_eq!((seeds.len(), w.len(), ix.size()), (27, 1396, 4_127_692_800));
    let mut f = BufWriter::new(std::fs::File::create("cover.bin")?);
    let mut put = |x: u32| f.write_all(&x.to_le_bytes()).unwrap();
    put(0x46544f32);
    for &v in &w {
        put(v);
    }
    for &a in &ix.cls.rep {
        for &p in &mt.a[a as usize] {
            put(*ix.class_entry(p));
        }
    }
    for m in 0..16 {
        for e in 0..369600 {
            put(mt.e[e][m]);
        }
    }
    for &v in sy.relab_e.iter().chain(sy.repos_e.iter()) {
        put(v);
    }
    for v in sy.relab_bits.iter().flatten().chain(mt.eref.iter()) {
        put(*v as u32);
    }
    let mut depth = HashMap::<usize, (u8, u32)>::new();
    let mut frontier = vec![];
    for (i, &t) in seeds.iter().enumerate() {
        let mut eq = vec![];
        ix.equivalents(t, &mut eq);
        assert!(eq.iter().all(|&j| j == t));
        println!("goal {i} slot {t} weight {}", w[t / ix.class_size()]);
        depth.insert(t, (0, 1 << i));
        frontier.push(t);
    }
    for d in 1..=5 {
        let mut next = Vec::new();
        let mut imgs = Vec::new();
        for &i in &frontier {
            let (a, e, ebits) = ix.decode(i);
            let x = Coords {
                a,
                e,
                ebits,
                b: 0,
                c: 0,
            };
            let bits = depth[&i].1;
            for m in 0..16 {
                let j = ix.index(&mt.apply(&x, m));
                imgs.clear();
                imgs.push(j);
                ix.equivalents(j, &mut imgs);
                for &q in &imgs {
                    let t = depth.entry(q).or_insert_with(|| {
                        next.push(q);
                        (d, 0)
                    });
                    if t.0 == d {
                        t.1 |= bits;
                    }
                }
            }
        }
        println!("cpu depth {d} slots {}", next.len());
        frontier = next;
    }
    assert_eq!(depth.len(), 2_572_218);
    let mut v: Vec<_> = depth.into_iter().collect();
    v.sort_unstable();
    put(v.len() as u32);
    for (i, (d, mask)) in v {
        put(i as u32);
        put(mask | ((d as u32) << 28));
    }
    // Reference transitions at a deterministic sample of slots.
    for n in 0..16384u64 {
        let i = ((n * 2741212543 + 13) % ix.size() as u64) as usize;
        let (a, e, ebits) = ix.decode(i);
        put(i as u32);
        for m in 0..16 {
            put(ix.index(&mt.apply(
                &Coords {
                    a,
                    e,
                    ebits,
                    c: 0,
                    b: 0,
                },
                m,
            )) as u32);
        }
    }
    f.flush()?;
    if std::env::args().any(|a| a == "--baseline") {
        let tab = build_ae_with(&ix, MoveSet::FACE, &seeds, "phase1", true);
        println!("CPU baseline {:?}", tab.hist);
        tab.save(std::path::Path::new("phase1.bin"))?;
    }
    Ok(())
}
