"""Bounded positive-only SAT test of the two selected-slice boundary states.

A timeout, resource limit, or unchecked UNSAT response proves nothing.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,hashlib,json,subprocess,time
from global_checker_candidate_sat import build,decode_model
from global_checker_guard_slice_seeds import ROOT
from family_wave_dual import check
from model import play,frames

def main(seconds):
    assert 1<=seconds<=5
    p=json.loads((ROOT/'results/global-checker-guard-boundary.json').read_text())
    out=[]
    for i,r in enumerate(p['rows']):
        x=bytes.fromhex(r['state'])
        assert play(bytes.fromhex(r['control']),[int(c,16) for c in r['control_to_state']])==x
        start=time.monotonic()
        f,bits,choice,goal=build(x,21)
        with TemporaryDirectory() as td:
            cnf=Path(td)/'case.cnf';f.dimacs(cnf)
            try:
                z=subprocess.run(['z3','-dimacs',f'-T:{seconds}','-memory:256',str(cnf)],
                    capture_output=True,text=True,timeout=seconds+3)
                status=z.stdout.splitlines()[0] if z.stdout else 'no output'
                row=dict(index=i,status=status,exit=z.returncode)
                if status=='s SATISFIABLE':
                    w=decode_model(z.stdout,f,choice)
                    check(x,w,21)
                    row['solution']=''.join(format(m,'x') for m in w)
            except subprocess.TimeoutExpired:
                row=dict(index=i,status='process timeout')
        row.update(variables=f.n,clauses=len(f.clauses),seconds=round(time.monotonic()-start,3))
        out.append(row)
    return dict(scope='Bounded positive-only test. No UNSAT certificate is checked.',
        solver_seconds_per_target=seconds,results=out)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seconds',type=int,default=3)
    print(json.dumps(main(p.parse_args().seconds),indent=2))
