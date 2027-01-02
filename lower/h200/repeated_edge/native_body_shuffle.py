"""Optional native deterministic fixture generation. No network or GPU."""
import ctypes
from pathlib import Path
import subprocess
import tempfile
from model import solved

HERE=Path(__file__).resolve().parent

class NativeBodies:
    """Own a temporary native library. Matches producer.bodies for uint32 seeds."""
    def __init__(self):
        self.tmp=tempfile.TemporaryDirectory()
        try:
            lib=Path(self.tmp.name)/'bodies.so'
            subprocess.run(['c++','-O3','-std=c++17','-shared','-fPIC',
                            str(HERE/'native_body_shuffle.cpp'),'-o',str(lib)],check=True)
            self.lib=ctypes.CDLL(str(lib))
            self.fn=self.lib.fto_body_shuffle
            self.fn.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_void_p]
            self.fn.restype=ctypes.c_int
        except BaseException:
            self.tmp.cleanup()
            raise

    def __call__(self,edge,seed):
        if len(edge)!=12 or not isinstance(seed,int) or not 0<=seed<2**32:
            raise ValueError('12-byte edge and uint32 seed required')
        base=edge+solved[36:]
        out=ctypes.create_string_buffer(4096*36)
        code=self.fn(base,seed,out)
        if code:raise ValueError(f'native body generation failed: {code}')
        data=out.raw
        return [data[i:i+36] for i in range(0,len(data),36)]

    def close(self):
        self.tmp.cleanup()

    def __enter__(self):return self
    def __exit__(self,*_):self.close()
