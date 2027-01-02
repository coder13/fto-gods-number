"""Small regression and negative controls for boundary expansion."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from extend23 import (FIXTURE, check, cpu_replies, from_solution, raw_input, read_bank,
                      read_parents, representative, search)
from model import frames, group_actions, play, solved, step, undo
from run import parse


class Extend(unittest.TestCase):
    def setUp(self):
        self.parents=list(read_parents(FIXTURE/'parents.tsv'))

    def test_boundary(self):
        stats,closed,pending=search(self.parents)
        self.assertEqual((stats['orbits'],len(closed),len(pending)),(21,40,15))
        self.assertEqual(stats['pending_by_side'],{'start':15,'end':0})
        self.assertEqual(len({raw_input(c) for c in pending}),15)
        for c in pending:
            self.assertEqual(play(c.x,undo(c.u)),solved)
        stats,closed,pending=search(self.parents,read_bank(FIXTURE/'bank.tsv'))
        self.assertEqual((len(closed),len(pending)),(64,0))
        self.assertEqual(len({(c.label,c.side,c.m) for c,w in closed}),64)
        for c,w in closed:
            self.assertIn(play(c.x,w),frames)
            self.assertLessEqual(len(w),23)

    def test_frame(self):
        _,u=self.parents[0]
        x=play(solved,u)
        for p,c in group_actions()[::31]:
            from extend23 import rename
            t=step(c,step(x,p))
            self.assertEqual(representative(t)[0],representative(x)[0])
            v=from_solution(t,rename(p,undo(u)))
            self.assertEqual(representative(play(solved,v))[0],representative(x)[0])

    def test_shorter_parent(self):
        # A padded 23-turn word is never a distance certificate.
        u=[1,2,3]*7+[5,13]
        stats,closed,pending=search([('p',u)],[(play(solved,u),undo(u[:-2]))])
        self.assertEqual(stats['parents_with_shortcut'],1)
        self.assertEqual(stats['closed_by_side']['end'],16)
        self.assertTrue(any(c.side=='start' for c in pending))
        self.assertTrue(all(c.side=='start' for c in pending))
        self.assertEqual(search([('short',u[:-2])])[0]['extensions'],0)

    def test_rejections(self):
        x,w=next(read_bank(FIXTURE/'bank.tsv'))
        with self.assertRaises(ValueError):check(x,w[:-1])
        with self.assertRaises(ValueError):search(self.parents,[(x,w+[0,8,1,9])])
        with self.assertRaises(ValueError):search(self.parents*2)
        with self.assertRaises(ValueError):search([('long',[0]*24)])
        with TemporaryDirectory() as d:
            p=Path(d)/'reply'
            raw=raw_input(search(self.parents)[2][0])
            p.write_text(raw+'\t\n')
            self.assertEqual(list(cpu_replies(p)),[])
            p.write_text(raw+'\tU\n')
            with self.assertRaises(ValueError):list(cpu_replies(p))


if __name__=='__main__':
    unittest.main()
