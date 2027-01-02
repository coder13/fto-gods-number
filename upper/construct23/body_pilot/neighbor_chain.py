"""Run a bounded sequence of pooled-neighbor family certificates on CPU."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]

def main(start,stage,count,max_missing,scratch):
    scratch.mkdir(parents=True,exist_ok=False)
    def run(args,cwd=ROOT):
        subprocess.run(list(map(str,args)),cwd=cwd,check=True)
    for n in range(start,start+count):
        tick=time.monotonic();screen=scratch/f'screen{n}'
        run([sys.executable,'-B',HERE/'wave_neighbor_cover.py',screen,'--stage',stage,'--materialize'])
        result=json.loads((screen/'screen.json').read_text());best=result['best'][0]
        if best['missing']>max_missing:
            print('Stopped at screen',n,'missing',best['missing'],flush=True);return
        run([sys.executable,'-B',HERE/'neighbor_family.py','prepare',n,screen])
        run([sys.executable,'-B',HERE/'neighbor_family.py','solve',n])
        trace=scratch/f'trace{n}'
        run([sys.executable,'-B',HERE/'neighbor_family.py','finish',n,trace])
        row=json.loads((HERE/f'neighbor-wave{n}/selection.json').read_text())['index_row']
        run([sys.executable,'-B',TOP/'gap_certificate.py','--custom',n,'--write'])
        run(['lean','-j1',TOP/f'Round{n}Gaps.lean'],ROOT/'lean')
        run([sys.executable,'-B',HERE/'certify_wave_families.py',trace,HERE/f'neighbor-wave{n}/bundle',row])
        print('Full family certified',row,'round',n,'seconds',round(time.monotonic()-tick,1),flush=True)
        stage+=1
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('start',type=int);p.add_argument('stage',type=int);p.add_argument('count',type=int)
    p.add_argument('scratch',type=Path);p.add_argument('--max-missing',type=int,default=20)
    a=p.parse_args();main(a.start,a.stage,a.count,a.max_missing,a.scratch.resolve())
