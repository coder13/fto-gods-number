"""Check optional SIMD reverse replay against independent physical controls."""
import random
import subprocess
from dual_replay import DualVerifier
from extend23 import check
from model import frames, play, undo

def main():
    rng=random.Random(41901)
    with DualVerifier(chunk_size=2, reverse_physical=True, simd_reverse=True) as verifier:
        for _ in range(1000):
            path=[rng.randrange(16) for _ in range(rng.randrange(24))]
            s=play(rng.choice(frames),path)
            w=undo(path)
            check(s,w)
            verifier.add(s,w)
        if verifier.verify()!=1000:raise ValueError("count")
        verifier.reset()
        verifier.add(bytes([255])*60,[])
        try:verifier.verify()
        except subprocess.CalledProcessError:pass
        else:raise ValueError("invalid state accepted")
    print("1000 dual controls and invalid-state rejection passed")

if __name__=="__main__":main()
