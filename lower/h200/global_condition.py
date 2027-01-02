"""Full-edge conditional centre counts for ranking, with no negative inference."""
from pathlib import Path
import subprocess
import argparse
from model import allow, group_actions, moves, solved, step, require, tables
from pair_minimum import PARTS, COLORS, write_actions

HERE=Path(__file__).resolve().parent


def generate(folder):
    tables()
    folder.mkdir(parents=True,exist_ok=True)
    for name in ['pair_minimum','global_condition','global_condition_min','global_triples',
                 'global_triples_count','family_wave_join']:
        subprocess.run(['c++','-march=native','-O3','-std=c++17',HERE/(name+'.cpp'),'-o',folder/name],check=True)
    with (folder/'actions').open('w') as f:
        write_actions(f)
    with (folder/'actions').open() as f, (folder/'edges').open('w') as out:
        subprocess.run([folder/'pair_minimum','--edge-census'],stdin=f,stdout=out,check=True)
    opposite=[step(x,y) for i,x in enumerate(moves) for j,y in enumerate(moves)
              if i%8<j%8 and step(x,y)==step(y,x)]
    require(len(opposite)==16 and len(set(opposite))==16,'commuting blocks')
    model=solved+bytes(sum(PARTS,[]))+bytes(sum(COLORS,[]))+b''.join(moves+opposite)
    model+=b''.join(p+c for p,c in group_actions())
    (folder/'model').write_bytes(model)
    with (folder/'layers').open('wb') as out:
        subprocess.run([folder/'global_condition',folder/'edges',folder],input=model,stdout=out,check=True)
    for d in (22,23):
        with (folder/f'min{d}').open('wb') as out:
            subprocess.run([folder/'global_condition_min',folder/f'd{d}'],stdout=out,check=True)
    with (folder/'triple_layers').open('wb') as out:
        subprocess.run([folder/'global_triples',folder/'edges',folder],input=model,stdout=out,check=True)
    with (folder/'counts').open('wb') as out:
        subprocess.run([folder/'global_triples_count',folder],stdout=out,check=True)
    (folder/'model_full').write_bytes(tables())
    probe(folder)


def probe(folder):
    paths=HERE/'results/global-splice-answers.tsv'
    bases=sorted({bytes.fromhex(row.split()[0])[24:] for row in paths.read_text().splitlines()})
    groups=b''.join(p+c for p,c in group_actions())
    inp=(folder/'model').read_bytes()+groups+allow+b''.join(solved[:24]+b for b in bases)
    subprocess.run(['c++','-march=native','-O3','-std=c++17',HERE/'global_triples_probe.cpp',
                    '-o',folder/'probe'],check=True)
    with (folder/'probe.txt').open('wb') as f:
        subprocess.run([folder/'probe',folder/'edges',folder],input=inp,stdout=f,check=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    generate(p.parse_args().folder.resolve())
