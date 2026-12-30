//! Replay the product law for the complete spatial corner domain on
//! sticker colours. No generated product table is used for the action.
use super::*;
use omelettehedron::{
    cube::{defs, permute_stickers},
    geometry::{rotation_group, transpose},
};

pub(super) fn audit() {
    let s = space();
    let d = defs();
    let inv = corner_inverse(s);
    let raw: Vec<Perm> = inv.into_iter().map(inverse).collect();
    let sites: Vec<usize> = d.corner_slots.iter().flatten().copied().collect();
    let stickers: Vec<_> = s
        .corners
        .states
        .iter()
        .map(|&(cp, co)| {
            Cube {
                cp,
                co,
                ..Cube::solved()
            }
            .to_stickers()
        })
        .collect();
    let key = |a: &[u8; 72]| -> [u8; 24] { std::array::from_fn(|j| a[sites[j]]) };
    let index: HashMap<_, _> = stickers
        .iter()
        .enumerate()
        .map(|(i, a)| (key(a), i))
        .collect();
    assert_eq!(index.len(), N_C);
    assert_eq!(raw.iter().collect::<HashSet<_>>().len(), N_C);
    assert_eq!(raw[0], std::array::from_fn(|j| j as u8));
    let actions: Vec<_> = d.move_perms[..16]
        .iter()
        .cloned()
        .chain(rotation_group().iter().map(|r| d.sm.whole(&transpose(r))))
        .collect();
    assert_eq!(actions.len(), 28);
    for (m, p) in actions.iter().enumerate() {
        assert!(sites.iter().all(|&j| sites.contains(&p[j])));
        let at = |i: usize| index[&key(&permute_stickers(&stickers[i], p))];
        let right = raw[at(0)];
        for (i, &a) in raw.iter().enumerate() {
            assert_eq!(raw[at(i)], perm(a, right));
        }
        // Check the lookup used for route endpoints on the original
        // fixed 960 starts as well as the spatial product identity.
        for i in 0..960 {
            let j = if m < 16 {
                move_tables().c[i][m] as usize
            } else {
                (m - 16) * 960 + i
            };
            assert_eq!(
                at(s.corners.of_fixed[i] as usize),
                s.corners.of_fixed[j] as usize
            );
        }
    }
    println!(
        "distinct spatial corners {} moves 16 rotations 12 sticker products {} fixed images {}",
        index.len(),
        N_C * actions.len(),
        960 * actions.len()
    );
}
