"""Probe every two-turn suffix in all frames, independent of job sharding."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from model import frames, moves, play, require, tables, undo


def test(engine):
    count = 0
    with TemporaryDirectory() as tmp:
        config = Path(tmp)/'cfg'
        config.write_bytes(tables())
        root = Path(tmp)/'root'
        for r,frame in enumerate(frames):
            for a in range(16):
                for b in range(16):
                    # First two reverse turns (a,b), then one more turn.
                    # Force the known suffix to pass the radius-2 filter.
                    w = [a,b,(a+3*b+5)%16]
                    x = play(frame,w)
                    root.write_bytes(bytes(k-24 for k in x[24:]))
                    # A fixed leading forward turn followed by a fresh tail
                    # is covered by the unrestricted normal search whenever
                    # all three moves have distinct non-opposite faces.
                    cmd = [engine,config,root,'3','2','0','1','64','0']
                    out = subprocess.run(cmd,input='0\n',text=True,
                                         capture_output=True,check=True).stdout
                    matched = False
                    for line in out.splitlines():
                        if line.startswith('hit '):
                            _,f,digits = line.split()
                            path = [] if digits=='-' else [int(c,16) for c in digits]
                            if play(frames[int(f)],undo(path)) == x:
                                matched = True
                                break
                    require(matched, f'lost frame {r} reverse path {w}')
                    count += 1
    print(count,'three-turn starts with all reverse pairs and frames passed')


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('engine',type=Path)
    test(ap.parse_args().engine.resolve())
