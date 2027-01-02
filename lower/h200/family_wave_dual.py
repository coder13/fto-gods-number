"""Check the fixed-edge dual finish and the conditional shortcut experiment."""
import argparse
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from family_wave_slice import BUCKETS, FREE, HERE, build, digest, projection, TOKENS, edge_orbits
from model import ROOT, require, identity, play, undo
from extend23 import check

SAVED = HERE/'results/family-wave/dual'


def audit(raw, lean=False):
    from model import moves, solved, step, corner_tree
    from family_wave_names import kernel
    from family_wave_many import reverse_of
    # Work with centre colours only. Traverse the B corner action on A
    # centres while freezing the other sites, including the edge trits.
    states = {}
    delegated = []
    for row in raw.splitlines():
        hx,side,w = row.split()
        x = bytes.fromhex(hx.decode())
        ans = [int(m,16) for m in w.decode()]
        require(side in (b'A',b'B') and x not in states, 'record')
        check(x,ans)
        states[x] = ans
        if side==b'A':
            delegated.append(len(ans))
    roots = [x for x in states if x[:24]==solved[:24]]
    require(len(roots)==1, 'root')
    branch = [3,4,6,7]
    action = [bytes(k if 24<=k<36 or (k>=36 and (k-36)//3 in branch) else v
                    for k,v in enumerate(moves[m])) for m in branch]
    reached = {roots[0]}
    stack = list(reached)
    while stack:
        x = stack.pop()
        for p in action:
            y = step(x,p)
            if y not in reached:
                reached.add(y)
                stack.append(y)
    require(reached==states.keys() and len(reached)==11520, 'slice')
    require(set(corner_tree())=={x[:24] for x in states}, 'corner actions')
    result = dict(states=len(states), bodies=len({x[24:] for x in states}), alternate=delegated,
                  sha256=sha256(raw).hexdigest())
    if lean:
        reverse = reverse_of([states])
        with TemporaryDirectory() as d:
            result['lean'] = kernel(Path(d),states,reverse)
        result['reverse'] = len(reverse)
    return result


def proof(path):
    def code(h):
        return '['+','.join(str(int(c,16)) for c in h)+']'
    rules = [line.split() for line in path.read_text().splitlines()]
    book = ',\n'.join('⟨'+code(w)+','+code(z)+'⟩' for w,z in rules)
    return """import Fto.Lower.FamilyWaveDual
namespace Fto.Lower.FamilyWaveDual
set_option maxRecDepth 20000
set_option maxHeartbeats 500000000
def saved : List Rule := [
""" + book + """]
theorem savedValid : saved.all valid = true := by decide +kernel
theorem savedRepair (r : Rule) (h : r ∈ saved) (s : State)
    (b : within s 13) (a : agrees r s) : within (run s r.original) 23 :=
  repairBook saved savedValid r h s b a
#print axioms savedRepair
end Fto.Lower.FamilyWaveDual
"""


def answers():
    solved = {}
    for j in range(2):
        for line in (SAVED/f'run{j}.answers').read_text().splitlines():
            h,z = line.split()
            x = bytes.fromhex(h)
            w = [int(m,16) for m in z]
            require(x not in solved, 'duplicate repaired position')
            check(x,w)
            solved[x] = w
    return solved


def rules():
    book = {}
    for line in (SAVED/'run.rules').read_text().splitlines():
        w,z = [[int(m,16) for m in h] for h in line.split()]
        d = play(identity,z+undo(w))
        require(len(w)==11 and len(z)<=10 and d[:36]==identity[:36] and d!=identity,'rule')
        book.setdefault(tuple(w),set()).add(d)
    require(len(book)==87 and sum(map(len,book.values()))==291,'rule totals')


def lean_check():
    from family_wave_rewrite import certificate
    source = 'import Fto.Sliced\n'+proof(SAVED/'run.rules')+"""
namespace Fto.Examples.FamilyWaveDual
open Sliced
set_option maxRecDepth 20000
set_option maxHeartbeats 500000000
""" + certificate('repairs',answers(),23)+'end Fto.Examples.FamilyWaveDual\n'
    subprocess.run(['lake','build','Fto.Lower.FamilyWaveDual','Fto.Sliced'],cwd=ROOT/'lean',check=True)
    log = subprocess.run(['lake','env','lean','-j1','--stdin'],input=source,text=True,
                         cwd=ROOT/'lean',capture_output=True,check=False)
    output = log.stdout+log.stderr
    expected = ' '.join(f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
                        for name in ('Fto.Lower.FamilyWaveDual.savedRepair',
                                     'Fto.Examples.FamilyWaveDual.repairs_solved'))
    require(log.returncode==0 and ' '.join(output.split())==expected,output[:2000])
    print(output,flush=True)
    result = audit(gzip.decompress((SAVED/'alternate.gz').read_bytes()),True)
    result['book_and_repairs'] = sha256(source.encode()).hexdigest()
    return result

def ints(line):
    words = line.split()
    require(len(words)%2==0, 'malformed count line')
    return {k:int(v) for k,v in zip(words[::2],words[1::2])}


def results(d):
    log = (d/'screen.txt').read_text().splitlines()
    scans = [ints(line) for line in log if line.startswith('blocks ')]
    sets = [list(map(int,line.split()[1:])) for line in log if line.startswith('keys')]
    controls = [ints(line.split(' direct_s')[0]) for line in log if line.startswith('direct_inputs')]
    require(len(scans)==len(sets)==len(controls)==2,'panels')
    totals = Counter()
    for j,k in enumerate(BUCKETS):
        check_lines = (d/f'run{k}').read_text().splitlines()
        first,all_hits = [ints(next(line for line in check_lines if line.startswith(tag+' '))
                         .split(' ',1)[1].split(' elapsed')[0]) for tag in ('first','all')]
        stats = scans[j]
        for key in ('blocks','old'):
            require(first[key]==all_hits[key]==stats[key], 'base coverage')
        require(first['digest']==all_hits['digest'] and first['fresh']==all_hits['fresh'], 'mixed coverage')
        require(all_hits['gaps']==all_hits['visits']==stats['gaps'], 'control')
        require(stats['overlap']<=min(stats['fixed'],all_hits['repairs']),'intersection')
        require(stats['fixed']<=controls[j]['direct_raw'],'raw total')
        updated = {int(line.split()[0]) for line in (d/f'run{j}.anchors').read_text().splitlines()}
        extra = {all_hits['digest']} if all_hits['fresh'] else set()
        require(len(extra)==all_hits['fresh'] and len(updated)==stats['fresh'], 'certificates')
        require(updated.isdisjoint(extra) and sorted(updated|extra)==sets[j], 'slice sets')
        require(len(sets[j])==stats['mixed']+stats['fresh'], 'joint keys')
        totals.update(stats)
        totals.update(controls[j])
        totals['alternate']+=all_hits['repairs']
        totals['alternate_probes']+=first['visits']
    totals['additional']=totals['fixed']+totals['alternate']-totals['overlap']
    totals['remaining']=totals['gaps']-totals['additional']
    totals['closed']=totals['old']+totals['fresh']+totals['mixed']
    return dict(totals)


def native(d, factors):
    base = d/'run'
    def compile_tool(name):
        subprocess.run(['c++','-O3','-std=c++17','-march=native','-pthread',
                        HERE/f'family_wave_{name}.cpp','-o',d/name],check=True)
    build(d)
    (d/'physical').write_bytes(projection())
    compile_tool('dual_probe')
    args = [d/'model',d/'physical']
    if factors is None:
        subprocess.run([d/'dual_probe',*args,base,'verify',SAVED/'run0.anchors',SAVED/'run1.anchors'],check=True)
    else:
        compile_tool('dual')
        hashes = json.loads((FREE/'result.json').read_text())['factors']
        inputs = [factors/f'g{k}.right' for k in BUCKETS]
        for j,(k,file) in enumerate(zip(BUCKETS,inputs)):
            require(digest(file)==hashes[file.name],'factors')
            dest = d/f'out{k}'
            with (d/f'run{k}').open('x') as out:
                subprocess.run([d/'dual',*args,file,'2',dest,'all'],check=True,stdout=out)
            expected = gzip.decompress((SAVED/'alternate.gz').read_bytes()) if not j else b''
            require(dest.read_bytes()==expected,'alternative slice')
        with (d/'screen.txt').open('x') as out:
            subprocess.run([d/'dual_probe',*args,base,'direct',*inputs],check=True,stdout=out)
        require(results(d)==results(SAVED),'search totals')
        for j in range(2):
            f=f'run{j}.anchors'
            require((d/f).read_bytes()==(SAVED/f).read_bytes(),'anchors')
    for f in ['run.rules','run0.answers','run1.answers']:
        require((d/f).read_bytes()==(SAVED/f).read_bytes(),'replay '+f)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lean',action='store_true',help='check all rules and selected witnesses in Lean')
    parser.add_argument('--run',type=Path,help='new output directory for native replay of all saved completions')
    parser.add_argument('--factors',type=Path,help='also rebuild the search from the free-palette input lists')
    args = parser.parse_args()
    require(args.run or not args.factors,'use --run with --factors')
    seen = set()
    for tok in TOKENS:
        images = edge_orbits(tok)
        require(len(images)==81 and all(s==576 and m==1 for (_,s),m in images.items()),'edge stabilizer')
        require(seen.isdisjoint(images),'overlap')
        seen.update(images)
    rules()
    summary = results(SAVED)
    require(summary==json.loads((SAVED/'result.json').read_text()),'summary')
    require(len(answers())==201,'shortcut answers')
    report = json.loads((SAVED/'lean.json').read_text())
    if args.lean:
        require(lean_check()==report,'Lean')
    else:
        sample = audit(gzip.decompress((SAVED/'alternate.gz').read_bytes()))
        require(sample=={k:report[k] for k in sample},'sample')
    if args.run:
        native(args.run.resolve(),args.factors)
    print('New gap repairs',summary['additional'],'remaining',summary['remaining'],
          'additional complete slices',summary['closed']-summary['old'])


if __name__ == '__main__':
    main()
