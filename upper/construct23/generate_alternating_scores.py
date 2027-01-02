"""Regenerate the selected A/B/A anchors. Run with project LEAN_PATH set.

The Lean certificate independently checks the selected data and separation.
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--lean', default='lean')
    parser.add_argument('--output', type=Path,
                        default=Path(__file__).with_name('AlternatingScoreData.lean'))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        scores, prior = root / 'scores.tsv', root / 'prior.txt'
        source = root / 'Export.lean'
        source.write_text(f'''import VariablePricedScores
open Fto Fto.Algebra Fto.Construct23.VariablePricedScores
open Fto.Construct23.VariableCheckerScores8 Fto.Construct23.CheckerSideSwap
def candidate (e : Edge) (m : Shift) := run solved ((tritWord e).map move ++ [bmove m])
#eval IO.FS.writeFile {json.dumps(str(scores))} (String.intercalate "\\n" ((List.finRange 81).flatMap fun e => (List.finRange 8).map fun m => s!"{{e.val}}\\t{{m.val}}\\t{{code (candidate e m)}}"))
#eval IO.FS.writeFile {json.dumps(str(prior))} (String.intercalate "\\n" ((List.finRange 105).map fun i => toString (code (run solved (prefixWord i)))))
''')
        subprocess.run([args.lean, '-j1', str(source)], check=True, stdout=subprocess.DEVNULL)
        known = set(map(int, prior.read_text().splitlines()))
        selected = {}
        def rank(e, m):
            return (sum((e // 3**j) % 3 != 0 for j in range(4)), e, m)
        for line in scores.read_text().splitlines():
            e, m, code = map(int, line.split())
            if code not in known and (code not in selected or rank(e, m) < rank(*selected[code])):
                selected[code] = (e, m)
        pairs = ',\n'.join(f'  ({e},{m})' for e, m in sorted(selected.values()))
        args.output.write_text('-- Selected by physical score, then independently checked in Lean.\n'
            'import Fto.Model\nnamespace Fto.Construct23.AlternatingScoreData\n'
            'def pairs : List (Fin 81 × Fin 8) := [\n' + pairs + ']\n'
            'end Fto.Construct23.AlternatingScoreData\n')


if __name__ == '__main__':
    main()
