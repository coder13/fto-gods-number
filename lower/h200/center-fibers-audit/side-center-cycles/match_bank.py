"""Try the fixed-corner/edge center bank against one verified full-state anchor.

Words are hexadecimal move indices. The anchor word runs from the indicated
goal frame to the anchor. The target is a 60-byte native state in hex.
"""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
H = HERE.parents[1]
sys.path.insert(0, str(H))
from model import frames, play, undo
from compile_cycles import reduce_adjacent, textword


def parse_word(text):
    if any(c not in '0123456789abcdef' for c in text):
        raise ValueError('word must contain lowercase hexadecimal move indices')
    return tuple(int(c, 16) for c in text)


def match(frame, anchor_word, target, cap, bank):
    if not 0 <= frame < len(frames) or len(target) != 60 or cap not in (21, 23):
        raise ValueError('invalid frame, target length or cap')
    anchor = play(frames[frame], anchor_word)
    best = None
    for word, center_action in [((), bytes(range(36, 60)))] + [
            (parse_word(row['word']), bytes.fromhex(row['centers'])) for row in bank]:
        candidate = anchor[:36] + bytes(anchor[i] for i in center_action)
        if candidate != target:
            continue
        combined = reduce_adjacent(anchor_word + word)
        if len(combined) <= cap and (best is None or (len(combined), combined) < (len(best), best)):
            assert play(frames[frame], combined) == target
            best = combined
    if best is None:
        return dict(matched=False, scope='This anchor and the exhibited bank only.')
    return dict(matched=True, cost=len(best), goal_frame=frame,
                goal_to_target=textword(best), target_to_goal=textword(undo(best)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frame', type=int, required=True)
    p.add_argument('--anchor-word', default='')
    p.add_argument('--target', required=True)
    p.add_argument('--cap', type=int, choices=(21, 23), default=23)
    args = p.parse_args()
    bank = json.loads((HERE / 'result.json').read_text())['pure_center_bank']
    print(json.dumps(match(args.frame, parse_word(args.anchor_word),
                           bytes.fromhex(args.target), args.cap, bank), indent=2))


if __name__ == '__main__':
    main()
