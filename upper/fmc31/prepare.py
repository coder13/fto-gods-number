"""Supply the window matcher with native states and 16 physical actions."""
import sys
from pathlib import Path
from lifts import convert

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'lower/h200'))
import model

if __name__ == '__main__':
    directory = Path(sys.argv[1])
    assert model.solved == convert.initial and model.rows == convert.rows
    (directory/'model.bin').write_bytes(b''.join(model.rows)+model.solved+model.allow)
    with Path(sys.argv[2]).open() as src:
        for line in src:
            q, c, b, raw, *hits = line.split()
            print(convert.project(list(map(int, raw))).hex(), *hits)
