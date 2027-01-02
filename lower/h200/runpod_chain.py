"""Finish copying family 1245, then follow family 1408 on the same pod."""
import sys
import time
from pathlib import Path

import runpod_pull
from runpod_guard import Runpod


def main():
    pod,name,base=sys.argv[1:]
    base=Path(base)
    call=Runpod()
    try:
        while True:
            try:
                count,done=runpod_pull.copy(call,pod,name,base/'snapshot')
                if not done:
                    raise RuntimeError('first stage not complete')
                print('first stage saved',count,flush=True)
                break
            except ValueError:
                raise
            except Exception as exc:
                print('first stage copy retry',type(exc).__name__,flush=True)
                time.sleep(60)
    finally:
        call.close()
    import runpod_next_pull
    sys.argv=[sys.argv[0],pod,name,str(base/'snapshot1408')]
    return runpod_pull.main()


if __name__=='__main__':
    raise SystemExit(main())
