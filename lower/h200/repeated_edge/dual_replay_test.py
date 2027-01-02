"""Check the native batch verifier against the independent Python verifier."""
import random, subprocess
from dual_replay import DualVerifier
from extend23 import check
from model import frames, play, undo

def main():
    rng=random.Random(4321)
    with DualVerifier() as verifier:
        for frame in frames:
            for move in range(16):
                x=play(frame,[move]);w=undo([move])
                check(x,w);verifier.add(x,w)
        for _ in range(1000):
            frame=rng.choice(frames)
            path=[rng.randrange(16) for _ in range(rng.randrange(24))]
            x=play(frame,path);w=undo(path)
            check(x,w);verifier.add(x,w)
        if verifier.verify()!=1192:raise ValueError('count')
        table=bytearray((verifier.root/'tables').read_bytes())
        table[16*60:16*60+16*72]=bytes(range(72))*16
        (verifier.root/'bad-table').write_bytes(table)
        result=subprocess.run([verifier.root/'verify',verifier.root/'bad-table',
                               verifier.root/'records'],capture_output=True,text=True)
        if result.returncode==0:raise ValueError('physical corruption accepted')
        verifier.reset()
        verifier.add(bytes([255])*60,[])
        try:verifier.verify()
        except subprocess.CalledProcessError:pass
        else:raise ValueError('native corruption accepted')
        try:verifier.reset()
        except ValueError:pass
        else:raise ValueError('failed batch reset accepted')
    print('1192 dual controls and corruption checks passed')

if __name__=='__main__':main()
