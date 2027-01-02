"""Run python3 -B twist_ball_fast.py 7 for exact checks through five and timings through seven."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
from twist_ball import solved,identity,D,BY_SITE,moves,play,step,ball,screen,require
from run import parse


def model():
    mid=play(solved,parse('0579e38d9cf9'))
    left=play(mid,[3,6])
    right=step(step(left,D),moves[4])
    rows=[solved,D,*moves,identity]
    for p,colors in BY_SITE.items():
        inv=bytes(p.index(i) for i in identity)
        m=moves.index(step(p,step(moves[0],inv)))
        rows.extend([p,[m],*(colors[k][:60] for k in range(24,36))])
    rows.extend([mid,left,right])
    return '\n'.join(' '.join(map(str,r)) for r in rows)+'\n'


def run(d):
    require(d in range(8),'radius')
    here=Path(__file__).resolve().parent
    data=model()
    with TemporaryDirectory(prefix='twist_ball_fast_',dir=here) as temp:
        exe=Path(temp)/'check'
        subprocess.run(['c++','-std=c++17','-O3',str(here/'twist_ball_fast.cpp'),'-o',exe],check=True)
        for i in range(d+1):
            out=subprocess.check_output([exe],input=(str(i)+'\n'+data).encode())
            layers,line,raw=out.split(b'\n',2)
            count,probes,exc,hits=map(int,line.split()[:4])
            print(i,layers.decode(),'| states probes exceptions hits edge-cache bfs_s screen_s',line.decode(),flush=True)
            if i==7:
                require((count,probes,exc,hits)==(1676268,15128835,726756,0),'radius seven mismatch')
            if i<=5:
                ref,sizes=ball(i)
                n,exceptions,found=screen(ref,16*len(ref),True)
                require(sizes==list(map(int,layers.split())) and
                        (count,probes,exc,hits)==(len(ref),n,len(exceptions),len(found)),'counts')
                require(len(raw)==60*(count+exc),'length')
                rows=[raw[j:j+60] for j in range(0,len(raw),60)]
                require(set(rows[:count])==ref and set(rows[count:])==exceptions,'exact sets')
                print('Python full-row comparison passed',i,flush=True)
        print('zero-turn and one-turn positive controls passed in both orientations with one bit')


if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 5)
