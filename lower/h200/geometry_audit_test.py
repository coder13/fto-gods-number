"""Check cached opening censuses against literal permutation replay."""
from hashlib import sha256
from itertools import product
import json
import unittest

from check_openings import checked_ids,reduced,turns
from geometry_audit import convert,frame_actions,geo,symmetries
from model import identity,play,stabilizer,step
from orbit_prefix import effect,openings
from run import parse,prefix_count
from target_ledger import catalogue_bases


class OpeningTest(unittest.TestCase):
    def test_all_catalogue_openings(self):
        # Taken from the pre-optimization checker. Include both complete
        # ordered ID lists and all three census counts for each family.
        digest=sha256()
        bases=catalogue_bases()
        self.assertEqual(sorted(bases),list(range(31,1438)))
        for i,base in sorted(bases.items()):
            row=json.dumps((openings(base),reduced(base)),separators=(',',':'))
            digest.update(f'{i} {row}\n'.encode('ascii'))
        self.assertEqual(digest.hexdigest(),
            'eec145a8adf874c7bcd92c89215b8876bcc80f2e51e742c86f034517d71ff2ce')

    def test_all_native_words_through_four(self):
        for depth in range(5):
            for w in product(range(16),repeat=depth):
                self.assertEqual(effect(w),play(identity,w))

    def test_full_body_comparison_including_first_face_centers(self):
        actions=frame_actions(tuple(turns[i] for i in range(16)))
        self.assertEqual(len(actions),576)
        for base in ['-','0123456789abcdef',catalogue_bases()[401],
                     catalogue_bases()[1161],catalogue_bases()[1410]]:
            start=geo.SOLVED
            for m in parse(base):
                start=step(start,turns[m])
            body=convert.project(start)[24:]
            # No center shortcut. Compare every action and its turn relabeling.
            full=[rename for p,c,rename in actions
                  if convert.project(step(c,step(start,p)))[24:]==body]
            self.assertEqual(list(symmetries(turns,start)),full)

    def test_checked_census_reuses_only_matching_inputs(self):
        a,b=(catalogue_bases()[i] for i in (1161,1167))
        first=reduced(a)
        self.assertIs(reduced(b),first)
        start=geo.SOLVED
        for m in parse(a):
            start=step(start,turns[m])
        actions=tuple(sorted(set(symmetries(turns,start))))
        n=prefix_count(dict(base=a,pair=False,orbit=True,split=4))
        reps=stabilizer(a)[1]
        keep=openings(a)
        self.assertIs(checked_ids(actions,reps,n,keep),first)
        for args in [(actions,reps,n+1,keep),(actions,reps,n,keep[1:]),
                     (actions,(),n,keep)]:
            with self.assertRaises(ValueError):
                checked_ids(*args)


if __name__=='__main__':
    unittest.main()
