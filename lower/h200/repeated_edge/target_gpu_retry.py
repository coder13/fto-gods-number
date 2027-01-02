"""One authorized retry after the recorded CUDA compile failure."""
from decimal import Decimal
import fcntl,json
from pathlib import Path
import target_gpu_trial as trial
trial.DIGEST='b46cd04032847afce7fe7ad84650f8cd0ef3fe1a04f74aad3f55f212cd106b25'

def reserve(root,name,gpu,rate):
    with (root/'budget.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        p=root/'budget.json';d=json.loads(p.read_text())
        rows=d['reservations']
        if len(rows)!=1:raise ValueError('retry already reserved or missing original')
        old=rows[0]
        receipt=json.loads((root/old['name']/'receipt.json').read_text())
        if (receipt.get('id')!='vf4081wi836edk' or not receipt.get('deleted_verified')
            or receipt.get('elapsed_s',999)>30 or old['gpu']!=gpu
            or rate!='0.89' or Decimal(old['reserved_usd'])!=Decimal('0.235')):
            raise ValueError('original receipt mismatch')
        # Reserve one full minute plus disk for the deleted startup, rounded up.
        old['original_reserved_usd']=old['reserved_usd']
        old['reserved_usd']='0.02'
        old['reconciliation']='24.83s verified deleted; conservative one-minute estimate, billing pending'
        amount=Decimal('0.235')
        if Decimal('0.02')+amount>Decimal('0.30'):raise ValueError('budget')
        rows.append(dict(name=name,gpu=gpu,reserved_usd=str(amount)))
        trial.save(p,d)
        return '0.255'
trial.reserve=reserve
if __name__=='__main__':trial.main()
