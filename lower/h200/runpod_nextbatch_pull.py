"""Copy the next batch using its checked-in family manifest."""
import runpod_batch_pull
from nextbatch_payload import FAMILIES

runpod_batch_pull.FAMILIES=FAMILIES

if __name__=='__main__':
    raise SystemExit(runpod_batch_pull.main())
