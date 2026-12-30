// Pointwise coverage from retained anchors in incomplete right-orbit rows.
use super::*;

const SHIFT_BITS: u32 = 20;
const SHIFT_MASK: u32 = (1 << SHIFT_BITS) - 1;

pub(super) struct Endpoint {
    pub(super) q: usize,
    pub(super) xb: Perm,
    pub(super) pc0: usize,
    pub(super) swapped: bool,
}

pub(super) struct Partial {
    offsets: Vec<u32>,
    data: Vec<u32>,
    relative: Relative,
    group: Group,
}

fn words(data: &[u8]) -> impl Iterator<Item = u32> + '_ {
    data.chunks_exact(4)
        .map(|word| u32::from_le_bytes(word.try_into().unwrap()))
}

impl Partial {
    pub(super) fn load(s: &Space, counts_file: &str, counts: &[u8]) -> Self {
        let path = format!("{counts_file}.partial");
        let bytes = fs::read(&path).unwrap_or_else(|err| panic!("{path}: {err}"));
        assert_eq!(bytes.len() % 4, 0);
        let data: Vec<_> = words(&bytes).collect();
        drop(bytes);
        let keys = counts.len() / 16;
        assert_eq!(data[..2], [0x31545250, keys as u32]);
        let capacity = data[2] as usize;
        assert!((1..=128).contains(&capacity));
        let mut offsets = vec![0; keys];
        let mut pos = 3;
        let mut previous = None;
        let mut rows = 0;
        let mut witnesses = 0;
        while pos < data.len() {
            let key = data[pos] as usize;
            let n = data[pos + 1] as usize;
            assert!(key < keys && previous.is_none_or(|last| last < key));
            assert!((1..=capacity).contains(&n));
            let row = &data[pos + 2..pos + 2 + n];
            let count = &counts[key * 16..][..16];
            assert!((1..N_H as u32).contains(&words(count).next().unwrap()));
            assert_eq!(row[0] >> SHIFT_BITS, words(count).nth(3).unwrap());
            assert!(row.is_sorted());
            for &score in row {
                assert!((12..=16).contains(&(score >> SHIFT_BITS)));
                assert!((score & SHIFT_MASK) < N_H as u32);
            }
            offsets[key] = u32::try_from(pos + 1).unwrap();
            pos += 2 + n;
            previous = Some(key);
            rows += 1;
            witnesses += n;
        }
        assert_eq!(
            rows,
            counts
                .chunks_exact(16)
                .filter(|count| (1..N_H as u32).contains(&words(count).next().unwrap()))
                .count()
        );
        progress!("{path} partial keys {rows} witnesses {witnesses}");
        Self {
            offsets,
            data,
            relative: Relative::new(s),
            group: Group::new(s),
        }
    }

    pub(super) fn covers(&self, key: usize, corner: usize, edge: usize) -> bool {
        let offset = self.offsets[key] as usize;
        if offset == 0 {
            return false;
        }
        let start = offset + 1;
        let target = corner * N_E + edge;
        self.data[start..start + self.data[offset] as usize]
            .iter()
            .any(|&score| {
                // The file stores edge-major shifts, while Group uses corner-major indices.
                let shift = (score & SHIFT_MASK) as usize;
                let anchor = (shift % N_C) * N_E + shift / N_C;
                let delta = self.relative.delta(&self.group, anchor, target);
                (score >> SHIFT_BITS) + self.group.dist[delta] as u32 <= 22
            })
    }

    pub(super) fn check(&self, input: &Input<'_>, endpoints: &[Endpoint], live: &mut [u64; 15]) {
        let transport = input.fast.as_ref().unwrap();
        for endpoint in endpoints {
            if *live == [0; 15] {
                break;
            }
            let corners = transport.corner_products(endpoint.pc0);
            let (shape, ways) = &input.t.norm[endpoint.q];
            for (block, bits) in live.iter_mut().enumerate() {
                let mut pending = *bits;
                while pending != 0 {
                    let bit = pending.trailing_zeros() as usize;
                    pending &= pending - 1;
                    let original = block * 64 + bit;
                    let initial = if endpoint.swapped {
                        input.swap[original]
                    } else {
                        original
                    };
                    let corner = corners[initial] as usize;
                    let rank = input.t.rank[pack(perm(endpoint.xb, input.inv[corner]))] as usize;
                    if ways.iter().any(|&(sym, edge)| {
                        let key = shape * N_MSET + input.t.sym_b[sym][rank] as usize;
                        let corner = input.s.corners.sym[corner][sym] as usize;
                        self.covers(key, corner, edge as usize)
                    }) {
                        *bits &= !(1 << bit);
                    }
                }
            }
        }
    }
}
