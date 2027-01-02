"""Summarize the measured serial stages for the four frozen transfers."""
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent
def real(p):
    return float(next(l.split()[1] for l in p.read_text().splitlines() if l.startswith('real ')))
def main():
    union=json.loads((HERE/'neighbor-union.json').read_text())
    transfers=[2.38]+[real(HERE/f'neighbor-rank{i}/transfer-time.log') for i in (1,2,3)]
    folders=[HERE/'neighbor6576-prefix5']+[HERE/f'neighbor-rank{i}' for i in (1,2,3)]
    certs=[real(p/'certify-time.log') for p in folders]
    # Source includes first pass, retries, failed symmetry pilot, certificate,
    # audit and independent archive replay, as documented in README.
    source=sum([3746.92,1130.933,403.004,21.11,48.96,29.51,13.231,27.35])
    incremental=round(sum(transfers)+sum(certs),3)
    total=round(source+incremental,3)
    print(json.dumps(dict(source_stage_seconds=round(source,3),transfer_seconds=transfers,
        certificate_and_replay_seconds=certs,incremental_stage_seconds=incremental,
        serial_stage_sum_seconds=total,neighbor_states=union['neighbor_union'],
        source_states=union['source_body'],total_states=union['total_with_source'],
        incremental_states_per_second=round(union['neighbor_union']/incremental,3),
        source_inclusive_states_per_second=round(union['total_with_source']/total,3),
        scope='Measured stage sum, excluding preparation, manual work, failed initial Lean builds and shared calibration allocation. Source construction charged once.'),indent=2))
if __name__=='__main__':main()
