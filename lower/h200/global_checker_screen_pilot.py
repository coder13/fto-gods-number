"""Bounded exact-join pilot. A partial miss provides no distance exclusion."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
from model import solved, play, require

HERE=Path(__file__).resolve().parent


def run_capped(cmd, deadline):
    remaining=deadline-time.monotonic()
    require(remaining>0,'pilot time budget exhausted')
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          text=True,start_new_session=True)
    try:
        out,err=proc.communicate(timeout=remaining)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid,signal.SIGKILL)
        proc.communicate()
        raise TimeoutError('pilot time budget exhausted') from None
    require(proc.returncode==0,'pilot failed: '+err[-1000:])
    return out


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--seconds',type=int,default=300)
    p.add_argument('--scramble',default='57a4ad96d67ca73d628b6da0')
    p.add_argument('--control',action='store_true')
    a=p.parse_args()
    require(1<=a.seconds<=300,'pilot limit')
    w=[int(c,16) for c in a.scramble]
    target=play(solved,w)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        case=root/'case.tsv'
        case.write_text('candidate\t'+target.hex()+'\t'+a.scramble+'\n')
        cmd=['python3','-B',str(HERE/'single_target.py'),'run',str(case),
             '--out',str(root/'trial'),'--threads','2','--first','701',
             '--stride','2599','--count','72']
        start=time.monotonic()
        deadline=start+a.seconds
        try:
            out=run_capped(cmd,deadline)
        except TimeoutError:
            print(json.dumps({'status':'pilot_timeout','seconds':round(time.monotonic()-start,3),
                              'exclusion':False},indent=2))
            return
        elapsed=time.monotonic()-start
        result=json.loads(out)
        checked=run_capped(['python3','-B',str(HERE/'single_target.py'),'verify',
                            str(root/'trial')],deadline)
        require(json.loads(checked)==result,'receipt replay mismatch')
        if a.control:
            control=root/'control'
            command=['python3','-B',str(HERE/'single_target.py'),'run',
                     str(HERE/'results/single-target/A.tsv'),'--out',str(control),
                     '--model',str(root/'trial/model'),'--threads','2',
                     '--first','158720','--count','1']
            known=json.loads(run_capped(command,deadline))
            v=run_capped(['python3','-B',str(HERE/'single_target.py'),'verify',
                          str(control)],deadline)
            require(json.loads(v)==known and known['status']=='witness'
                    and known['depth']==23,'known positive control')
            result['positive_control']={'status':known['status'],
                                        'turns':len(known['solution'])}
        result['elapsed_including_setup']=round(elapsed,3)
        result['sample_only']=True
        result['exclusion']=False
        print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__':
    main()
