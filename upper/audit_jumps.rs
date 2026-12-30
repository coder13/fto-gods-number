// Independent replay of serialized short returns and representative long
// returns in the order read by long.cu. The lifted images are checked by
// factoring conjugation and relabelling on the physical sticker action.
use omelettehedron::{
    chen::space::space,
    coord::triple_pieces,
    cube::{defs, Cube},
    geometry::class_preserving_group,
};
use std::io::Read;

const Q: usize = 37260;
type Config = [u8; 24];
type Turn = [usize; 24];
fn cfg(x: Cube) -> Config {
    std::array::from_fn(|i| if i < 12 { x.xa[i] } else { x.ep[i - 12] })
}
fn play(mut a: Config, turns: &[Turn; 16], n: usize, mut w: u64, b: usize) -> Config {
    assert!((b >> (w & 15)) & 1 == 1);
    for _ in 0..n {
        let t = &turns[(w & 15) as usize];
        a = t.map(|j| a[j]);
        w >>= 4;
    }
    assert_eq!(w, 0);
    a
}
fn main() {
    let top: usize = std::env::args()
        .nth(1)
        .unwrap_or("9".into())
        .parse()
        .unwrap();
    assert!((9..=10).contains(&top));
    let d = defs();
    let s = space();
    let z = Cube::solved();
    let physical = s
        .pat
        .pmove
        .map(|m| d.sm.face_turn((m / 2) as usize, m % 2 == 0));
    let actions: [Turn; 16] = std::array::from_fn(|m| {
        let p = &physical[m];
        let mut src = [usize::MAX; 24];
        for i in 0..12 {
            let j = d.a_pos.iter().position(|&y| y == p[d.a_pos[i]]).unwrap();
            src[j] = i;
            let dest = d.edge_slots[i].map(|j| p[j]);
            let k = d.edge_slots.iter().position(|&pair| pair == dest).unwrap();
            src[k + 12] = i + 12;
        }
        assert!(src.iter().all(|&j| j < 24));
        src
    });
    let mut header = [0u8; 4 * (3 + 24 * 16)];
    std::fs::File::open("anchors.bin")
        .unwrap()
        .read_exact(&mut header)
        .unwrap();
    let info = |j: usize| u32::from_le_bytes(header[4 * j..4 * j + 4].try_into().unwrap()) as usize;
    assert_eq!(info(0), 0x414e4331);
    let b = info(1);
    let states: Vec<_> = s
        .pat
        .cfg
        .iter()
        .map(|&i| {
            let (xa, ep) = s.cfgs[i as usize];
            cfg(Cube { xa, ep, ..z })
        })
        .collect();
    assert_eq!(states.len(), Q);
    let replay = |u: usize, v: usize, n: usize, w: u64| {
        assert!((b >> ((w >> (4 * (n - 1))) & 15)) & 1 == 1);
        assert_eq!(play(states[u], &actions, n, w, b), states[v]);
    };
    for (file, size) in [("near5.bin", 264384), ("far5.bin", 4443984)] {
        let data = std::fs::read(file).unwrap();
        assert_eq!(data.len(), size * 16);
        for raw in data.chunks_exact(16) {
            let read = |i| u16::from_le_bytes([raw[i], raw[i + 1]]) as usize;
            let n = read(2);
            assert!((3..=5).contains(&n));
            assert_eq!(read(6), 0);
            replay(
                read(0),
                read(4),
                n,
                u64::from_le_bytes(raw[8..].try_into().unwrap()),
            );
        }
        println!("{file} verified {size} physical endpoints");
    }
    let data = std::fs::read(format!("orbit-jumps{top}.bin")).unwrap();
    let at = |i: usize| u32::from_le_bytes(data[4 * i..4 * i + 4].try_into().unwrap()) as usize;
    assert_eq!(at(0), 0x51465430 + top);
    assert_eq!(at(2), 27);
    let lift = 3 + Q;
    let image = lift + 81 * Q;
    let rename = image + 24 * Q;
    let off = rename + 24 * 256;
    let jumps = off + 28;
    assert_eq!(data.len(), 4 * (jumps + 2 * at(1)));
    assert_eq!((at(off), at(off + 27)), (0, at(1)));
    let group = class_preserving_group();
    assert_eq!(group.len(), 24);
    // Check every byte substitution and the move-conjugation identity
    // on all 72 sticker indices, including moves outside the target.
    for (k, g) in group.iter().enumerate() {
        let r = d.sm.whole(g);
        let map = |m| info(3 + 16 * k + m);
        for m in 0..16 {
            for i in 0..72 {
                assert_eq!(r[physical[m][i]], physical[map(m)][r[i]]);
            }
        }
        for v in 0..256 {
            assert_eq!(at(rename + 256 * k + v), map(v % 16) + 16 * map(v / 16));
        }
        for q in 0..Q {
            let (xa, ep) = s.cfgs[s.pat.cfg[q] as usize];
            let x = Cube { xa, ep, ..z }.conjugate(g).unwrap();
            assert_eq!(cfg(x), states[at(image + 24 * q + k)]);
        }
    }
    // Moves only gather the edge labels, so these substitutions commute
    // with *every* sequence, including an excursion's interior.
    for e in 0usize..81 {
        let mut lab = [255; 12];
        for (j, t) in triple_pieces().iter().enumerate() {
            for i in 0..3 {
                lab[t[i] as usize] = t[(i + e / 3usize.pow(j as u32)) % 3];
            }
        }
        for (q, &a) in states.iter().enumerate() {
            let mut x = a;
            for v in &mut x[12..] {
                *v = lab[*v as usize];
            }
            assert_eq!(x, states[at(lift + 81 * q + e)]);
        }
    }
    let mut origin = [None; 27];
    for q in 0..Q {
        let code = at(3 + q);
        if code & 65535 == 0 {
            assert!(origin[code >> 16].replace(q).is_none());
        }
    }
    let mut multiplicity = [0u64; 27];
    for q in 0..Q {
        let code = at(3 + q);
        let (r, k, e) = (code >> 16, code >> 8 & 255, code & 255);
        assert!(k < 24 && e < 81);
        let y = at(image + 24 * origin[r].unwrap() + k);
        assert_eq!(at(lift + 81 * y + e), q);
        multiplicity[r] += 1;
    }
    println!(
        "{} physical images, {} relabellings, {Q} source codes",
        24 * Q,
        81 * Q
    );
    let mut total = 0u64;
    let mut hist = [0u64; 11];
    for r in 0..27 {
        let (lo, hi) = (at(off + r), at(off + r + 1));
        assert!(lo <= hi && hi <= at(1));
        for j in lo..hi {
            let header = at(jumps + 2 * j);
            let n = (header >> 16) & 15;
            assert!((6..=top).contains(&n) && header >> 20 < 256);
            let word = (at(jumps + 2 * j + 1) as u64) | (((header >> 20) as u64) << 32);
            replay(origin[r].unwrap(), header & 65535, n, word);
            hist[n] += 1;
            total += multiplicity[r];
        }
    }
    println!(
        "orbit {top} stored {} by length {:?} lifted endpoints {total}",
        at(1),
        &hist[6..=top]
    );
}
