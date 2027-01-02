"""Stage a second family in the existing disposable Runpod container.

Invoked with a base64-encoded runner and the exact catalogue row.
"""
import base64
from pathlib import Path
import subprocess
import sys


def main():
    runner=base64.b64decode(sys.argv[1],validate=True)
    row=sys.argv[2].strip()
    if len(row.split())!=3:
        raise ValueError('invalid catalogue row')
    source=Path('/tmp/fto-trial')
    dest=Path('/tmp/fto-next')
    dest.mkdir()
    for name in ('lower','upper','lean'):
        (dest/name).symlink_to(source/name,target_is_directory=True)
    rows=(source/'catalogue').read_text().splitlines()
    rows.extend(['1 1 -'] * max(0,1408-30-len(rows)))
    rows[1408-31]=row
    (dest/'catalogue').write_text('\n'.join(rows)+'\n')
    (dest/'runner.sh').write_bytes(runner)
    with (dest/'output.log').open('xb') as log:
        process=subprocess.Popen(['bash','runner.sh'],cwd=dest,stdin=subprocess.DEVNULL,
                                 stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    print('started family 1408',process.pid,flush=True)


if __name__=='__main__':
    main()
