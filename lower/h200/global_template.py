"""Build the exact unnamed-centre index and compare against independent controls."""
from pathlib import Path
from itertools import permutations, product
from functools import cache
import argparse,json,subprocess
from global_condition import HERE,PARTS,COLORS
from global_gaps import answers
from neighbor_seeds import transform_body
from model import group_actions,solved,play,require
from prefix23 import words
from twist_packed import model
from run import ways

G=group_actions()


@cache
def ties(e):
    # Independent minimization over all 576 images, not the C++ edge graph.
    raw=e+solved[36:]
    es=[transform_body(raw,g)[:12] for g in range(len(G))]
    k=min(es)
    return tuple(i for i,x in enumerate(es) if x==k)


def named(b):
    return min(transform_body(b,i) for i in ties(b[:12]))


def shape(b):
    def forget(y):
        labels={}
        return y[:12]+bytes(labels.setdefault(a,len(labels)) for a in y[12:])
    return min(forget(transform_body(b,i)) for i in ties(b[:12]))


def recolorings(b):
    for a,c in product(permutations(COLORS[0]),permutations(COLORS[1])):
        t=bytes.maketrans(bytes(sum(COLORS,[])),bytes(a+c))
        yield b.translate(t)


def small(layers):
    seen={}
    families=set()
    positions=0
    for d in range(4):
        for w in words(d):
            b=play(solved,w)[24:]
            k=shape(b)
            if k in seen:continue
            seen[k]=b
            h=sum(shape_identity(transform_body(b,i))==shape_identity(b) for i in range(576))
            require(48%h==0,'orbit')
            positions+=(48//h)*576*11520
            families.update(named(y) for y in recolorings(b))
        require([len(seen),len(families),positions]==layers[d][2:],'small exhaustive count')
    return list(seen.values())


def shape_identity(b):
    labels={}
    return b[:12]+bytes(labels.setdefault(a,len(labels)) for a in b[12:])


def checks(folder,projection):
    levels=[list(map(int,r.split())) for r in (folder/'levels').read_text().splitlines()]
    require(len(levels)==11,'levels')
    for n,(d,size,count,families,positions) in enumerate(levels):
        require(n==d and size+(levels[d-1][2] if d else 0)==count and
                count<=families<=576*count and positions<=48*11520*families,'layer')
    samples=small(levels)
    blocks=[(d, (projection/f'all{d}').read_bytes()) for d in (7,8,9)]
    probes={int(r.split()[0]):list(map(int,r.split()[1:])) for r in
            (projection/'probe.txt').read_text().splitlines()}
    for d,data in blocks:
        require(len(data)==36*probes[d][1],'sample size')
    bank=answers([HERE/'results/global-splice-answers.tsv'])
    controls=[]
    for d in (7,8,9):
        controls.extend((d,play(x,w[:-d])[24:]) for x,w in bank.items())
    # Exact membership through three turns, including all name choices.
    extra=[y for b in samples for y in recolorings(b)]
    queries=b''.join(raw for d,raw in blocks)+b''.join(b for d,b in controls)+b''.join(extra)
    out=subprocess.check_output([folder/'lookup','9'],input=queries,cwd=folder)
    require(len(out)*36==len(queries),'lookup size')
    cut=0
    counts={}
    bases=sorted({x[24:] for x in bank})
    hits=[]
    for d,data in blocks:
        roots,starts,passed,any_names,labelled,specific=probes[d]
        vals=out[cut:cut+starts];cut+=starts
        kept=(projection/f'accepted{d}').read_bytes()
        require(len(kept)==36*any_names,'sample filter')
        admitted={kept[j:j+36] for j in range(0,len(kept),36)}
        exact=[data[36*j:36*j+36] for j,v in enumerate(vals) if v<=d]
        require(all(b in admitted for b in exact),'lost feasible template')
        live=len(exact)
        paths=(projection/f'paths{d}').read_bytes()
        width=23-d
        require(len(paths)==width*starts and len(bases)*2048==starts,'prefix data')
        for j,v in enumerate(vals):
            if v>d:continue
            b=bases[j//2048]
            prefix=paths[width*j:width*(j+1)]
            y=play(solved[:24]+b,prefix)[24:]
            require(y==data[36*j:36*j+36],'prefix replay')
            hits.append(f"{b.hex()}\t{''.join(format(m,'x') for m in prefix)}\t{y.hex()}\t{d}\t{v}\n")
        counts[d]=dict(roots=roots,prefixes=starts,edge_pass=passed,
                       triple_template_pass=any_names,triple_label_assignments=labelled,
                       triple_original_pass=specific,exact_template_pass=live,
                       total_normal_prefixes=ways(-1,23-d))
    require(all(v<=d for (d,b),v in zip(controls,out[cut:cut+len(controls)],strict=True)),
            'lost archived solution')
    cut+=len(controls)
    require(len(out[cut:])==len(extra) and max(out[cut:])<=3,'lost short solution')
    for i in range(len(samples)):
        require(len(set(out[cut+i*576:cut+i*576+576]))==1,'renaming changed depth')
    (folder/'hits.tsv').write_text(''.join(hits))
    return dict(layers=[dict(zip(['depth','new_templates','templates','families','positions'],v)) for v in levels],
                index_bytes=(folder/'templates').stat().st_size,
                archived_checks=len(controls),short_recolourings=len(extra),samples=counts)


def build(folder,reuse):
    folder.mkdir(parents=True,exist_ok=True)
    flags=['c++','-std=c++17','-march=native','-O3','-pthread']
    if not reuse:
        model(folder)
        subprocess.run(flags+[HERE/'global_template.cpp','-o',folder/'run'],check=True)
        with (folder/'levels').open('w') as out:
            subprocess.run([folder/'run','10'],cwd=folder,stdout=out,check=True)
    subprocess.run(flags+[HERE/'global_template_lookup.cpp','-o',folder/'lookup'],check=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('projection',type=Path)
    p.add_argument('--reuse',action='store_true')
    args=p.parse_args()
    root=args.folder.resolve()
    build(root,args.reuse)
    print(json.dumps(checks(root,args.projection.resolve()),indent=2))
