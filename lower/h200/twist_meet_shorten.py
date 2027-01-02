"""Test local reductions of the verified 24-turn fallback."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from model import allow,moves,play
from twist_meet import TWIST,check,parse

WORD='0579e38d9cf9421463854aeb'


def main():
    word=parse(WORD)
    check(word,24)
    data=[*moves,TWIST,play(TWIST,word),allow]
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'shorten'
        subprocess.run(['c++','-std=c++17','-O3',str(Path(__file__).with_suffix('.cpp')),'-o',exe],check=True)
        hit=subprocess.check_output([exe],input='\n'.join(' '.join(map(str,row)) for row in data)+'\n'+WORD+'\n',text=True).strip()
    if hit: check(parse(hit))
    else: print('no shortening in tested edits')


if __name__=='__main__': main()
