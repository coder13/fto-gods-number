import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ledger import verify
from model import solved
from palette_ledger import PaletteLedger, N, BODIES, RECORD
from run import parse


class LedgerTests(unittest.TestCase):
    def test_first_good_word_wins(self):
        b=PaletteLedger(solved[24:])
        w=[0,8]*10+[0,0,0]
        self.assertTrue(b.offer(solved,w))
        self.assertFalse(b.offer(solved,[]))
        self.assertEqual(b.total,1)
        self.assertEqual(b.unpack(*RECORD.unpack(b.records))[1],w)
        k=b.slot(solved)//N
        self.assertEqual(len(list(b.outstanding(k))),N-1)
        self.assertEqual(sum(b.counts),1)
        with self.assertRaises(ValueError):b.export(k)
        with TemporaryDirectory() as td:
            p=Path(td)/'part'
            b.save(p)
            self.assertEqual(b.mask,PaletteLedger.load(p,b.body(575)).mask)
            data=bytearray(p.read_bytes())
            data[-1]^=1
            p.write_bytes(data)
            with self.assertRaises(ValueError):PaletteLedger.load(p,b.body(0))

    def test_reject_false_credit(self):
        b=PaletteLedger(solved[24:])
        for w in [[0],[1,9]*12,[16],[-1]]:
            with self.assertRaises(ValueError):b.offer(solved,w)
        self.assertEqual(b.total,0)
        for k in range(BODIES):
            for row in [0,723,N-1]:
                self.assertEqual(b.slot(b.state(k*N+row)),k*N+row)
        t=bytearray(solved)
        t[36],t[39]=t[39],t[36]
        with self.assertRaises(ValueError):b.offer(t,[])
        self.assertFalse(any(b.mask))

    def test_full_body(self):
        data=(Path(__file__).parent/'results/solved-body.txt.gz').read_bytes()
        h,*lines=gzip.decompress(data).decode().splitlines()
        b=PaletteLedger(bytes.fromhex(h.split()[1]))
        k=b.slot(solved)//N
        for i,line in enumerate(lines):
            self.assertTrue(b.offer(b.state(k*N+i),parse(line)))
        self.assertFalse(list(b.outstanding(k)))
        self.assertEqual(b.total,N)
        self.assertEqual(verify(-1,b.export(k))[1:6],verify(-1,data)[1:6])


if __name__=='__main__':unittest.main()
