"""Rebuild complete family ledgers and a deduplicated joint coverage audit."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess

from global_gaps import ROOT, selected, answers, starts, implied
from model import require, corner_tree, solved, play
from run import fmt, parse
from extend23 import check


def rebuild(src,out,targets,answers_path):
    groups=selected(src/'gaps.tsv',8)
    cases={x:u for x,u,y in starts(targets)}
    require(len(cases)==389 and list(cases)==[x for xs in groups.values() for x in xs],
            'wrong gap enumeration')
    require(all(len(u)==24 for u in cases.values()),'expected 24-turn scrambles')
    bank=answers([answers_path])
    require(bank.keys()<=cases.keys(),'unknown answer')
    out.mkdir()
    # Never mutate the earlier evidence. Expose only the three inputs.
    for name in ['model','complete.txt','individual.tsv']:
        (out/name).symlink_to((src/name).resolve())
    (out/'wanted.txt').write_text(''.join(b.hex()+'\n' for b in sorted(groups)))
    shutil.copyfile(answers_path,out/'extra.tsv')
    subprocess.run(['c++','-O3','-std=c++17',ROOT.parent/'global_trace.cpp',
                    '-o',out/'trace'],check=True)
    with (out/'trace.tsv').open('x') as f:
        subprocess.run(['./trace'],cwd=out,stdout=f,check=True)
    require([line.split()[0] for line in (out/'trace.tsv').read_text().splitlines()]
            ==[b.hex() for b in sorted(groups)],'partial reconstruction')
    return groups,cases,bank


def finish(src,out,groups,cases,bank):
    indices={x:i for i,x in enumerate(sorted(corner_tree()))}
    prior=set(bytes.fromhex(row.split()[0]) for row in (src/'completed.tsv').read_text().splitlines())
    require(prior.isdisjoint(groups),'already complete target')
    covered=set()
    before=len(bank)
    for line in (out/'trace.tsv').read_text().splitlines():
        key,left=line.split()
        b=bytes.fromhex(key)
        if int(left):continue
        covered.add(b)
        text=(out/(key+'.txt')).read_text().splitlines()
        require(text[0]=='FTO1 '+key and len(text)==11521,'invalid reconstruction')
        for x in groups[b]:
            w=parse(text[1+indices[x[:24]]])
            check(x,w)
            if x not in bank or len(bank[x])>len(w):bank[x]=w
    # The native union includes every new solved representative. All other
    # corner rows of these families were already covered by the baseline.
    derived=implied(cases,bank)
    with (out/'supplement.tsv').open('x') as f,(out/'pending.tsv').open('x') as pending, \
            (out/'derived.tsv').open('x') as inferred:
        for i,(x,u) in enumerate(cases.items()):
            if x in bank:
                check(play(solved,parse(u)),bank[x])
                print(x.hex(),fmt(bank[x]),sep='\t',file=f)
            elif x in derived:
                print(x.hex(),fmt(derived[x]),sep='\t',file=inferred)
            else:
                print('gap'+str(i),play(solved,parse(u)).hex(),u,sep='\t',file=pending)
    joint=out/'union'
    joint.mkdir()
    for name in ['model','complete.txt']:(joint/name).symlink_to((src/name).resolve())
    raw=(src/'individual.tsv').read_bytes()
    require(raw.endswith(b'END\n') and raw.count(b'END\n')==2,'missing input terminator')
    (joint/'individual.tsv').write_bytes(raw[:-4]+(out/'supplement.tsv').read_bytes()+b'END\n')
    subprocess.run(['c++','-O3','-std=c++17',ROOT.parent/'global_inverse.cpp',
                    '-o',joint/'audit'],check=True)
    with (joint/'counts.txt').open('x') as f:
        subprocess.run(['./audit'],cwd=joint,stdout=f,check=True)
    current=set(bytes.fromhex(row.split()[0]) for row in (joint/'completed.tsv').read_text().splitlines())
    require(prior|covered<=current,'a complete family disappeared')
    # Independent count after propagation. The derived paths are deliberately
    # absent from the union inputs, so the two computations must agree.
    left=cases.keys()-bank.keys()-derived.keys()
    actual=selected(joint/'gaps.tsv',8)
    require(left=={x for b in groups for x in actual.get(b,[])},'pending set mismatch')
    print(json.dumps(dict(targets=len(cases),families=len(groups),helper_answers=before,
                    extra_by_reconstruction=len(bank)-before,derived=len(derived),
                    pending=len(left),pending_families=len({x[24:] for x in left}),
                    reconstructed_complete=len(covered),native_new=len(current-prior),
                    baseline=sha256((src/'gaps.tsv').read_bytes()).hexdigest(),
                    supplement=sha256((out/'supplement.tsv').read_bytes()).hexdigest()),indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--targets',type=Path,default=ROOT/'global-gaps-targets.tsv')
    p.add_argument('--answers',type=Path,default=ROOT/'global-gaps-answers.tsv')
    a=p.parse_args()
    finish(a.source,a.out,*rebuild(a.source,a.out,a.targets,a.answers))
