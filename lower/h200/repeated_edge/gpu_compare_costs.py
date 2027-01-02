"""Compute scoped cost estimates from the saved comparison evidence."""
import argparse
import json
import re
import statistics
import tarfile
from pathlib import Path


def compare(root):
    rows = []
    for receipt_path in sorted(root.glob('*/receipt.json')):
        receipt = json.loads(receipt_path.read_text())
        if receipt.get('benchmark_rc') != 0:
            continue
        with tarfile.open(receipt_path.parent/'evidence.tar.gz') as archive:
            report = json.load(archive.extractfile('report.json'))
        rate = float(receipt['rate'])
        for dataset in ('248862', '99549'):
            records = [r for r in report['records']
                       if r['dataset'] == dataset and r['iteration'] > 0]
            if not records or not all(r['oracle_match'] for r in records):
                raise ValueError('missing verified warm records')
            device_ms = statistics.median(float(re.search(
                r'device_scan_ms ([0-9.]+)', r['device']).group(1)) for r in records)
            wall_s = statistics.median(r['wall_s'] for r in records)
            rows.append(dict(gpu=receipt['gpu'], dataset=dataset, rate_usd_h=rate,
                             device_ms=device_ms, wall_s=wall_s,
                             device_usd_per_million_token_scan=rate*device_ms/3_600_000,
                             wall_usd_per_million_token_scan=rate*wall_s/3600))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.root), indent=2))
