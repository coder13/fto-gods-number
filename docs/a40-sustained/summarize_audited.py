"""Combine the measured rounds using disjoint edge classes across rounds.

This reuses the same conservative two-turn counting argument as extension_count.
The projection assumes the observed rate continues and sufficient new classes
exist. It is not a proof of global coverage.
"""
import argparse, gzip, json, os, subprocess, sys, tempfile, time
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('--input',type=Path,default=Path(__file__).with_name('results.json.gz'))
p.add_argument('--output',type=Path,default=Path(__file__).with_name('estimate.json'))
args=p.parse_args()
root=Path(__file__).resolve().parent
with gzip.open(args.input,'rt') as f: report=json.load(f)['report']
rounds=report['rounds']
if not rounds: raise ValueError('No completed rounds')
plan=rounds[0]['selection'][:2]
for r in rounds:
    plan.extend(r['selection'][2:])
uncovered=sum(int(l.split()[7])-int(l.split()[13])
              for r in rounds for row in r['selection'][2:] for l in row['lanes'])
fresh=sum(sum(row['fresh']) for row in plan[2:])
seconds=sum(r['stages']['round_total'] for r in rounds)
start=time.monotonic()
with tempfile.TemporaryDirectory(prefix='fto-estimate-') as tmp:
    d=Path(tmp)
    data=d/'jan1-gpu'/'data'
    data.mkdir(parents=True)
    for name in ('model.json','edge-actions.txt'):
        (data/name).symlink_to(root/'jan1-gpu'/'data'/name)
    (d/'jan1-cover').mkdir()
    (d/'jan1-cover'/'input2.txt').symlink_to(root/'jan1-cover'/'input2.txt')
    (data/'plan.json').write_text(json.dumps(plan))
    (data/'pipeline.json').write_text(json.dumps({'panels':{'held_out':{
        'uncovered':uncovered,'fresh_slices':fresh,'pipeline':{'warm_s':seconds}}}}))
    raw=subprocess.check_output([sys.executable,'-B',str(root/'audit_extension_count.py')],
        env=dict(os.environ,FTO_PANEL_ROOT=str(d)),text=True)
    union=json.loads(raw)
census=654336112126691174304
volume=union['layers'][-1]['cumulative_bound']
rate=volume/seconds if seconds else 0
by_round=[dict(round=r['round'],seconds=r['stages']['round_total'],
               base=r['extension']['original'],
               within_round_two_turn=r['extension']['layers'][-1]['cumulative_bound'],
               fresh_slices=sum(sum(x['fresh']) for x in r['selection'][2:]))
          for r in rounds]
out=dict(completed_rounds=len(rounds),measured_round_seconds=seconds,
         setup_seconds=sum(report['setup'].values()),
         total_benchmark_wall_seconds=report['wall_seconds'],
         census=census,globally_deduplicated_scoped_bound=volume,
         base_bound=union['original'],layers=union['layers'],
         scoped_classes_per_second=rate,
         conditional_hours_at_observed_rate=census/rate/3600 if rate else None,
         conditional_months_at_observed_rate=census/rate/3600/720 if rate else None,
         required_classes_per_second_for_4_months=census/(4*720*3600),
         required_classes_per_second_for_5_months=census/(5*720*3600),
         per_round=by_round,aggregation_seconds=time.monotonic()-start,
         caveat='Initial reservations are excluded. The union excludes collisions within the measured rounds using edge classes. '
                'It does not establish coverage of the whole puzzle, supply of enough new '
                'classes, or the time to close all remaining states. The conditional time '
                'assumes the observed yield continues indefinitely.')
args.output.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('completed_rounds','scoped_classes_per_second',
    'conditional_hours_at_observed_rate','conditional_months_at_observed_rate','aggregation_seconds')}))
