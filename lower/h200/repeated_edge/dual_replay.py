"""Batch dual-model replay tables and verifier for positive certificates."""
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from extend23 import GOALS
from model import moves,frames
from positive import convert,stickers32

HERE=Path(__file__).resolve().parent

def tables():
    physical={convert.move(name):bytes(p) for name,p in stickers32.moves().items()}
    # The conversion is a direct sticker lookup for corners and centres.
    sites=[];values=[]
    for i in range(24):
        j=9*convert.native.index(convert.initial[i])+i//8
        sites.append((j,j))
        values.append([convert.native[a] for a in range(8) for b in range(8)])
    for (i,j),pair in zip(convert.edges,convert.facepairs):
        sites.append(tuple(9*f+3+(3-i//2-j//2) for f in pair))
        values.append([convert.edgeID.get(tuple(sorted((a,b))),255)
                       for a in range(8) for b in range(8)])
    for i in range(36,60):
        j=9*convert.native.index(convert.initial[i]-36)+6+i%3
        sites.append((j,j))
        values.append([36+convert.native[a] for a in range(8) for b in range(8)])
    assert len(sites)==len(values)==60
    return (b''.join(moves)+b''.join(physical[i] for i in range(16))+
            b''.join(frames)+b''.join(GOALS[f] for f in frames)+
            b''.join(bytes(s) for s in sites)+b''.join(bytes(v) for v in values))

class DualVerifier:
    """Queue native states and solutions, then validate before accepting them."""
    def __init__(self, chunk_size=None, reverse_physical=False, simd_reverse=False):
        if chunk_size not in (None, 1, 2, 3, 4):
            raise ValueError('invalid replay chunk size')
        if reverse_physical and chunk_size is None:
            raise ValueError('reverse replay requires chunks')
        if simd_reverse and not reverse_physical:
            raise ValueError('SIMD replay requires reverse physical replay')
        self.chunk_size=chunk_size
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        try:
            (self.root/'tables').write_bytes(tables())
            source=('simd_reverse_replay.cpp' if simd_reverse else
                    'reverse_replay.cpp' if reverse_physical else
                    'dual_replay.cpp' if chunk_size is None else 'chunk_replay.cpp')
            subprocess.run(['c++','-O3','-std=c++17',str(HERE/source),
                            '-o',str(self.root/'verify')],check=True)
            self.stream=(self.root/'records').open('wb')
            self.count=0
            self.verified=False
        except BaseException:
            self.tmp.cleanup()
            raise

    def reset(self):
        """Start a new batch after successful verification."""
        if not self.stream.closed or not self.verified:
            raise ValueError('previous batch not verified')
        self.stream=(self.root/'records').open('wb')
        self.count=0
        self.verified=False

    def add(self, x, w):
        if len(x)!=60 or len(w)>23 or any(not 0<=m<16 for m in w):
            raise ValueError('invalid replay input')
        self.stream.write(x+bytes([len(w)])+bytes(w)+bytes(23-len(w)))
        self.count+=1

    def verify(self):
        self.stream.close()
        args=[self.root/'verify',self.root/'tables',self.root/'records']
        if self.chunk_size is not None:
            args.append(str(self.chunk_size))
        n=int(subprocess.check_output(args,text=True))
        if n!=self.count:
            raise ValueError('replay count mismatch')
        self.verified=True
        return n

    def close(self):
        self.stream.close()
        self.tmp.cleanup()

    def __enter__(self):
        return self

    def __exit__(self,*_):
        self.close()
