// Import sorted (fixed corner, transposed colour rank) survivors.
// Rebuild the exact CPU plans before accepting any row. Each pair is
// checked against U for every route. Completeness still relies on the
// GPU enumeration and the independent count comparison.
use super::*;
use std::io::BufReader;

fn word(f: &mut impl Read) -> usize {
    let mut b = [0; 4];
    f.read_exact(&mut b).unwrap();
    u32::from_le_bytes(b) as usize
}
pub(super) struct Pairs {
    file: BufReader<File>,
    colours: Vec<Perm>,
    count: usize,
}

impl Pairs {
    pub(super) fn new(path: &str, failures: usize) -> Self {
        let mut file = BufReader::new(File::open(path).unwrap());
        assert_eq!(word(&mut file), 0x31525053);
        let count = word(&mut file);
        assert_eq!(word(&mut file), failures);
        let mut colours: Vec<_> = (0..N_MSET).map(|i| mset().unrank(i as u32)).collect();
        colours.sort_unstable_by_key(|&x| pack(x));
        assert!(colours.windows(2).all(|w| pack(w[0]) < pack(w[1])));
        Self {
            file,
            colours,
            count,
        }
    }
    pub(super) fn slots(&mut self) -> Vec<String> {
        let start = self.file.stream_position().unwrap();
        let mut ids = HashSet::new();
        let mut slots = Vec::new();
        for _ in 0..self.count {
            let slot = word(&mut self.file);
            assert!(ids.insert(slot));
            slots.push(slot.to_string());
            let n = word(&mut self.file);
            let m = word(&mut self.file);
            assert!((1..=32).contains(&n) && (1..=960 * N_MSET).contains(&m));
            self.file
                .seek(SeekFrom::Current((12 * n + 4 * m) as i64))
                .unwrap();
        }
        assert_eq!(
            self.file.stream_position().unwrap(),
            self.file.get_ref().metadata().unwrap().len()
        );
        self.file.seek(SeekFrom::Start(start)).unwrap();
        slots
    }
    pub(super) fn consume(
        &mut self,
        slot: usize,
        first: Perm,
        hs: &[Perm],
        s: &Space,
        inv: &[Perm],
        masks: &[u32],
        rank: &[u32],
    ) -> (usize, Vec<(usize, Vec<u64>)>) {
        let f = &mut self.file;
        assert_eq!(word(f), slot);
        assert_eq!(word(f), hs.len() + 1);
        let n = word(f);
        for expected in std::iter::once(&first).chain(hs) {
            let mut p = [0; 12];
            f.read_exact(&mut p).unwrap();
            assert_eq!(p, *expected);
        }
        let mut previous = None;
        let mut rows: Vec<(usize, Vec<u64>)> = Vec::new();
        for _ in 0..n {
            let v = word(f);
            assert!(previous.is_none_or(|p| p < v) && v < 960 * N_MSET);
            previous = Some(v);
            let u = v / N_MSET;
            let y = self.colours[v % N_MSET];
            let ci = inv[s.corners.of_fixed[u] as usize];
            let z = pack(perm(y, ci));
            let check = |x: usize| assert_ne!(masks[x / 32] >> (x % 32) & 1, 0);
            check(z);
            for &h in hs {
                check(pack(perm(perm(y, h), ci)));
            }
            if rows.last().is_none_or(|r| r.0 != u) {
                rows.push((u, vec![0; N_MSET.div_ceil(64)]));
            }
            let bits = &mut rows.last_mut().unwrap().1;
            let i = rank[z] as usize;
            assert!(i < N_MSET && (bits[i / 64] >> (i % 64) & 1) == 0);
            bits[i / 64] |= 1 << (i % 64);
        }
        (n, rows)
    }
    pub(super) fn finish(&mut self) {
        assert_eq!(self.file.read(&mut [0]).unwrap(), 0);
    }
}
