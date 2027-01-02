"""Read-only billing and cleanup audit for the frozen GPU comparison receipts."""
import argparse
import json
from pathlib import Path
import signal

from runpod_guard import Runpod, timeout


def audit(root):
    receipts = [json.loads(p.read_text()) for p in root.glob('*/receipt.json')]
    completed = [r for r in receipts if r.get('benchmark_rc') == 0]
    if len(completed) != 3 or not all(r.get('deleted_verified') and r.get('id') for r in completed):
        raise ValueError('expected three verified benchmark receipts')
    signal.signal(signal.SIGALRM, timeout)
    client = Runpod()
    try:
        inventory = client('list-pods', {'includeClusterPods': True})
        page = inventory['pagination']
        pods = inventory['pods']
        if page['hasNextPage'] or page['nextCursor'] is not None or page['returned'] != len(pods):
            raise ValueError('incomplete inventory')
        ids = {p['id'] for p in pods}
        names = {p['name'] for p in pods}
        if any(r['id'] in ids for r in completed):
            raise ValueError('benchmark pod still present')
        rows = []
        for r in sorted(completed, key=lambda x: x['gpu']):
            billing = client('list-pod-billing', {'podId': r['id'], 'lastN': 2,
                                                  'bucketSize': 'day', 'limit': 100})
            if billing['pagination']['hasNextPage'] or not billing['metadata']['recordCount']:
                raise ValueError('incomplete billing')
            totals = billing['metadata']['totals']
            rows.append({'gpu': r['gpu'], 'hourly_usd': r['rate'],
                         'gpu_usd': totals['gpuAmount'], 'disk_usd': totals['diskAmount'],
                         'total_usd': totals['totalAmount'], 'absent': True})
        return {'trials': rows, 'total_billed_usd': sum(r['total_usd'] for r in rows),
                'uncompleted_trial_names_absent': all(r['name'] not in names for r in receipts
                                                      if r not in completed),
                'scope': 'Three completed comparison pods, provider billing read. Other pods untouched.'}
    finally:
        client.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.root), indent=2))
