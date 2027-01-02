"""Check canonical gap receipts and generate their Lean replay certificate."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from short_receipts import ROOT, frames, play
from model import corner_tree

sys.path.insert(0,str(ROOT/'upper'))
from sliced import batch

HERE=Path(__file__).resolve().parent

def generate(extra=False, single=False, double=False, round3=False, round4=False, round5=False, round6=False, splice=False, custom=None):
    corners=sorted(corner_tree())
    rows=[line.split() for line in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]
    lines=(HERE/'extend_gaps.tsv').read_text().splitlines()
    if custom is not None:
        lines=(HERE/f'round{custom}_hits.tsv').read_text().splitlines()
    elif splice:
        lines=(HERE/'splice_hits.tsv').read_text().splitlines()
    elif round6:
        lines=(HERE/'round6_hits.tsv').read_text().splitlines()
    elif round5:
        lines=(HERE/'round5_hits.tsv').read_text().splitlines()
    elif round4:
        lines=(HERE/'round4_hits.tsv').read_text().splitlines()
    elif round3:
        lines=(HERE/'round3_hits.tsv').read_text().splitlines()
    elif double:
        lines=(HERE/'doubleton_hits.tsv').read_text().splitlines()
    elif single:
        lines=(HERE/'singleton_hits.tsv').read_text().splitlines()
    elif extra:
        known={tuple(line.split()[:2]) for line in lines}
        known.update(tuple(line.split()[:2]) for line in (HERE/'wave_direct.tsv').open())
        lines=[line for line in (HERE/'wave_gaps.tsv').read_text().splitlines()
               if tuple(line.split()[:2]) not in known]
    records=[]
    seen=set()
    for line in lines:
        row,corner,word=line.split()
        row,corner=int(row),int(corner)
        assert str(corner) in rows[row][3:]
        s=corners[corner]+bytes.fromhex(rows[row][0])
        w=tuple(int(c,16) for c in word)
        assert len(w)<=23 and s not in seen
        seen.add(s)
        f=frames.index(play(s,w))
        records.append((int.from_bytes(s,'little'),w,f))
    out=StringIO()
    with redirect_stdout(out):
        print('''import Fto.Sliced
namespace Fto.Sliced.Construct23Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192''')
        name=f'round{custom}' if custom is not None else 'splice' if splice else 'roundSix' if round6 else 'roundFive' if round5 else 'roundFour' if round4 else 'roundThree' if round3 else 'double' if double else 'single' if single else 'extra' if extra else 'gaps'
        batch(records,name)
        print(f'theorem count : {name}.count = {len(records)} := by decide +kernel')
        print(f'''theorem within23 (i : Fin {name}.count) : within (lane {name}.start i.val) 23 := by
  have h := {name}Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound {name} h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Gaps
#print axioms Fto.Sliced.Construct23Gaps.within23''')
    text=out.getvalue()
    if custom is not None:
        return text.replace('Construct23Gaps',f'Construct23Round{custom}Gaps')
    return text.replace('Construct23Gaps','Construct23SpliceGaps' if splice else 'Construct23RoundSixGaps' if round6 else 'Construct23RoundFiveGaps' if round5 else 'Construct23RoundFourGaps' if round4 else 'Construct23RoundThreeGaps' if round3 else 'Construct23DoubletonGaps' if double else 'Construct23SingletonGaps' if single else 'Construct23ExtraGaps') if extra or single or double or round3 or round4 or round5 or round6 or splice else text

if __name__=='__main__':
    extra='--extra' in sys.argv
    single='--singletons' in sys.argv
    double='--doubletons' in sys.argv
    round3='--round3' in sys.argv
    round4='--round4' in sys.argv
    round5='--round5' in sys.argv
    round6='--round6' in sys.argv
    splice='--splice' in sys.argv
    custom=int(sys.argv[sys.argv.index('--custom')+1]) if '--custom' in sys.argv else None
    text=generate(extra,single,double,round3,round4,round5,round6,splice,custom)
    path=HERE/(f'Round{custom}Gaps.lean' if custom is not None else 'SpliceGaps.lean' if splice else 'RoundSixGaps.lean' if round6 else 'RoundFiveGaps.lean' if round5 else 'RoundFourGaps.lean' if round4 else 'RoundThreeGaps.lean' if round3 else 'DoubletonGaps.lean' if double else 'SingletonGaps.lean' if single else 'ExtraGaps.lean' if extra else 'Gaps.lean')
    if '--write' in sys.argv: path.write_text(text)
    assert path.read_text()==text
    print('Canonical gap receipts replayed; Lean source matches.')
