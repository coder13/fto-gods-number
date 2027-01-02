"""Generate direct Lean witness checks for previously unproved pooled targets.

The resulting theorems check the complete target and scramble in the kernel.
They do not depend on the native route search for their soundness.
"""
import argparse,json
from pathlib import Path
from global_checker_pooled_schedule import digest
from global_checker_pooled_concrete import state,word
from global_checker_pooled_closure import decode
from model import corner_tree,frames,play,require

def main(schedule,evidence,exclude,out):
    r=json.loads(schedule.read_text());e=json.loads(evidence.read_text())
    require(e.get('schedule_sha256',e.get('report_sha256'))==digest(schedule.read_bytes()),
            'schedule binding')
    x=json.loads(exclude.read_text())
    old={(p['target'],p['corner']) for p in x['proofs']}
    bodies={b['source']:bytes.fromhex(b['body']) for b in r['bodies']}
    corners=sorted(corner_tree()); entries=[]; seen=set()
    for p in e['proofs']:
        key=p['target'],p['corner']
        require(key not in seen,'duplicate target');seen.add(key)
        if key in old:continue
        s=corners[key[1]]+bodies[key[0]];w=decode(p['scramble'])
        require(len(w)<=23 and play(s,w) in frames,'replay')
        entries.append((key,s,w,frames.index(play(s,w))))
    namespace=f'Fto.Lower.PooledDirect{r["stage"]}'
    lines=['import Fto.Lower.PooledCertificate',f'namespace {namespace}','open Fto',
           'set_option maxRecDepth 8192']
    for j,(key,s,w,f) in enumerate(entries):
        lines += [f'-- Family {key[0]}, corner {key[1]}',
                  f'theorem case{j} : within {state(s)} 23 := by',
                  f'  refine ⟨{word(w)}, by decide, {f}, ?_⟩',
                  '  funext i',
                  f'  have hh : ∀ i : Site, run {state(s)} {word(w)} i = Orbit.frame {f} i := by decide +kernel',
                  '  exact hh i']
    lines += [f'#print axioms case{j}' for j in range(len(entries))]
    lines += [f'end {namespace}']
    with out.open('x') as f:f.write('\n'.join(lines)+'\n')
    print(f'Generated {len(entries)} direct kernel checks')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for x in ('schedule','evidence','exclude','output'):p.add_argument(x,type=Path)
    a=p.parse_args();main(a.schedule,a.evidence,a.exclude,a.output)
