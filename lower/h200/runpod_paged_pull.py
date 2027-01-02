"""Compatibility entry point. The delta copier now pages automatically."""
import runpod_delta_pull as delta
from runpod_delta_pull import copy, page


if __name__=='__main__':
    raise SystemExit(delta.main())
