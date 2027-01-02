"""Conservatively reserve the maximum cost of each capped project rental."""
import argparse
from decimal import Decimal
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

LEDGER=Path(__file__).resolve().parent/'results/runpod-a40/budget.json'


def total(data):
    return sum((Decimal(r['hours'])*Decimal(r['rate']) for r in data['rentals']),
               Decimal('0'))


def reserve(data,name,hours,rate):
    hours,rate=Decimal(hours),Decimal(rate)
    if not name or any(r['name']==name for r in data['rentals']):
        raise ValueError('duplicate or empty rental name')
    if not hours.is_finite() or not rate.is_finite() or hours<=0 or rate<=0:
        raise ValueError('invalid reservation')
    if 'deadline_utc' in data:
        deadline=datetime.fromisoformat(data['deadline_utc'].replace('Z','+00:00'))
        if datetime.now(timezone.utc)+timedelta(hours=float(hours))>deadline:
            raise ValueError('project deadline exceeded')
    if total(data)+hours*rate>Decimal(data['limit']):
        raise ValueError('project budget exceeded')
    data['rentals'].append(dict(name=name,hours=str(hours),rate=str(rate)))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--reserve',nargs=3,metavar=('NAME','HOURS','ALL_IN_HOURLY_RATE'))
    a=ap.parse_args()
    data=json.loads(LEDGER.read_text())
    if a.reserve:
        reserve(data,*a.reserve)
        tmp=LEDGER.with_suffix('.tmp')
        tmp.write_text(json.dumps(data,indent=2)+'\n')
        tmp.replace(LEDGER)
    print('reserved',total(data),'of',data['limit'])


if __name__=='__main__':
    main()
