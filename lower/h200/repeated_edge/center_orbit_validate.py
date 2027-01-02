"""Validate the centre-action index on all frozen pair headers and positive controls."""
import argparse
import subprocess
import tempfile
from pathlib import Path
import producer as R

HERE = Path(__file__).resolve().parent

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--compiler', default='c++')
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        paths = []
        for pair, (_, jobs, _, key) in enumerate(R.PAIRS):
            bodies = R.bodies(bytes.fromhex(key), 20261231+pair)
            data = bytearray(b''.join(R.moves+R.frames)+b''.join(R.END.core))
            for face, _, _, rows, edge, trit in (R.setup_job(j, bodies) for j in jobs):
                data += bytes([face])+R.END.trit[trit]+edge+b''.join(rows)
            path = root/f'{pair}.bin'
            path.write_bytes(data)
            paths.append(str(path))
        manifest = root/'inputs.txt'
        manifest.write_text('\n'.join(paths)+'\n')
        exe = root/'validate'
        subprocess.run([a.compiler, '-O3', '-std=c++17', '-x', 'c++',
                        str(HERE/'center_orbit_bench.cpp'), '-o', str(exe)], check=True)
        subprocess.run([str(exe), str(manifest)], check=True)

if __name__ == '__main__':
    main()
