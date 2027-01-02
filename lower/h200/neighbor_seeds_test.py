"""Exhaustive local checks for the neighbour shortening rules."""
import unittest

from model import identity, moves, play, step
from neighbor_seeds import COMMUTES, eligible, simplify_neighbor


class NeighborTests(unittest.TestCase):
    def test_every_prefix_and_incoming_turn(self):
        for a in range(16):
            for b in range(16):
                word = [a, b] + [0]*21
                for m in range(16):
                    for commuting in (False, True):
                        permitted = bool(eligible(word, commuting) & (1<<(m%8)))
                        shortened = simplify_neighbor(m, word, commuting)
                        self.assertEqual(permitted, shortened is not None)
                        if shortened is not None:
                            self.assertLessEqual(len(shortened), 23)
                            self.assertEqual(play(step(identity,moves[m]),shortened),
                                             play(identity,word))

    def test_long_words_never_receive_short_word_flag(self):
        for a in range(16):
            for b in range(16):
                word = [a,b]+[0]*21
                for commuting in (False,True):
                    self.assertFalse(eligible(word,commuting) & 256)
        self.assertEqual(eligible([0]*22,True),256)

    def test_commuting_table(self):
        for a in range(16):
            for b in range(16):
                self.assertEqual(COMMUTES[a][b],
                                 step(moves[a],moves[b]) == step(moves[b],moves[a]))


if __name__ == '__main__':
    unittest.main()
