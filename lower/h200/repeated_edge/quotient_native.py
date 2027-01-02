"""Optional batched native implementation of quotient_audit.key."""
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory


class NativeCanonical:
    """Reuse one compiled executable and one validated action table per session."""
    def __init__(self, group):
        self.temp = TemporaryDirectory(prefix='fto-quotient-')
        self.root = Path(self.temp.name)
        self.exe = self.root/'quotient'
        self.groups = self.root/'groups'
        try:
            if len(group)!=576 or any(len(p)!=60 or len(c)!=60 for p,c in group):
                raise ValueError('action table')
            subprocess.run(['c++','-O3','-std=c++17',
                str(Path(__file__).with_name('quotient_batch.cpp')),
                '-o',str(self.exe)],check=True)
            self.groups.write_bytes(b''.join(p+c for p,c in group))
        except BaseException:
            self.close()
            raise

    def keys(self, states):
        states=list(states)
        if any(len(x)!=60 for x in states):
            raise ValueError('state length')
        if not states:return []
        source=self.root/'states';dest=self.root/'keys'
        source.write_bytes(b''.join(states))
        subprocess.run([self.exe,self.groups,source,dest],check=True,capture_output=True)
        raw=dest.read_bytes()
        if len(raw)!=64*len(states):
            raise ValueError('canonical output length')
        return [(raw[i:i+60],*struct.unpack_from('<HH',raw,i+60))
                for i in range(0,len(raw),64)]

    def close(self):
        self.temp.cleanup()

    def __enter__(self):
        return self

    def __exit__(self,*_):
        self.close()
