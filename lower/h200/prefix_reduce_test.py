"""Independent checks for the offline shared-prefix experiment."""
import gzip
import json
import unittest
from collections import defaultdict
from tempfile import TemporaryDirectory
from audit_rows import physical_maps, physical_play
from model import frames, group_actions, moves, play, solved, step, tables, undo
from neighbor_seeds import canonical
from positive import convert, stickers32
from prefix_reduce import HERE, compile_helper, endpoints, lift, ranked
from run import parse


class TestPrefix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tables()
        tmp=TemporaryDirectory(prefix='prefix_reduce')
        cls.addClassCleanup(tmp.cleanup)
        cls.exe=compile_helper(tmp.name)

    def test_endpoints(self):
        for b,_,k in ranked():
            if k not in (1,4): continue
            rows=list(endpoints(self.exe,b))
            for key,w,g in rows[::257]:
                state=play(solved[:24]+b,w)
                self.assertEqual(key,canonical(state[24:])[0])
                p,c=group_actions()[g]
                self.assertEqual(key,step(c,step(state,p))[24:])

    def test_inverse(self):
        # Every move, every transport, independently of search order.
        for g,(p,c) in enumerate(group_actions()):
            for m,q in enumerate(moves):
                a,=lift((),g,(m,))
                self.assertEqual(step(moves[a],p),step(p,q))

    def test_real_shared_solutions(self):
        # Use both completed siblings of source 56. A solution for the
        # first body's corner also gives a solution for a (possibly
        # different) corner of the other sibling at a shared endpoint.
        root=HERE/'results/neighbors-20261231'
        files={bytes.fromhex(r['body']):root/r['file']
               for r in json.loads((root/'manifest.json').read_text())['certificates']}
        a,b=[x for x,i,k in ranked() if i==56]
        source={w:(key,g) for key,w,g in endpoints(self.exe,a)}
        dest=defaultdict(list)
        for key,w,g in endpoints(self.exe,b):
            dest[key].append((w,g))
        goals={convert.project(y):y for r in stickers32.frames()
               for y in [step(stickers32.SOLVED,r)]}
        geo=physical_maps()
        successes=0
        with gzip.open(files[a],'rt') as f:
            self.assertEqual(next(f).split(),['FTO1',a.hex()])
            for line in f:
                word=tuple(parse(line.strip()))
                if word[:4] not in source: continue
                key,g=source[word[:4]]
                if key not in dest: continue
                # Invert the canonical->source map without calling lift.
                p,_=group_actions()[g]
                suffix=tuple(next(j for j,m in enumerate(moves)
                                  if step(moves[i],p)==step(p,m)) for i in word[4:])
                canonical_goals=[goal for goal in frames if play(goal,undo(suffix))[24:]==key]
                self.assertEqual(len(canonical_goals),1)
                for w,h in dest[key]:
                    result=lift(w,h,suffix)
                    self.assertEqual(len(result),len(word))
                    valid=[goal for goal in frames if play(goal,undo(result))[24:]==b]
                    self.assertEqual(len(valid),1)
                    goal=valid[0]
                    start=play(goal,undo(result))
                    physical=physical_play(goals[goal],undo(result),geo)
                    self.assertEqual(convert.project(physical),start)
                    self.assertEqual(physical_play(physical,result,geo),goals[goal])
                    successes+=1
                if successes>=128: break
        self.assertGreaterEqual(successes,128)


if __name__=='__main__':
    unittest.main()
