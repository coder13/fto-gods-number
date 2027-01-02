"""Check the joint 81-offset search, colour conditions and replacement paths."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from extend23 import check
from family_wave_rewrite import certificate, packed
from family_wave_slice import FREE, BUCKETS, HERE, TOKENS, build, digest, projection, edge_orbits
from family_wave_dual import SAVED as DUAL
from model import ROOT, identity, play, require, undo

SAVED = HERE/'results/family-wave/offsets'


def decode(s):
    return [int(m,16) for m in s]


def books(d):
    groups = [[],[]]
    zero = set()
    for row in (d/'rules').read_text().splitlines():
        k,h,original,z = row.split()
        k,h = int(k),int(h)
        w,v = decode(original),decode(z)
        require(k in (0,1) and len(v)<=10+k and len(w) in (11,12) and len(w)>10+k, 'lengths')
        diff = play(identity,v+undo(w))
        require(diff[:36]==identity[:36] and diff!=identity,'permutations')
        if h%81==0:
            zero.add((original,diff))
        groups[k].append((v,undo(w)))
    expected = {(w,play(identity,decode(z)+undo(decode(w)))) for w,z in
                (row.split() for row in (DUAL/'run.rules').read_text().splitlines())}
    require(len(zero)==291 and zero==expected, 'prior table')
    require([len(g) for g in groups]==[7419,633], 'book size')
    return groups


def solved(d):
    bank = {}
    for j in range(2):
        for row in (d/f'answers{j}').read_text().splitlines():
            h,z = row.split()
            x,w = bytes.fromhex(h),decode(z)
            check(x,w)
            require(x not in bank,'duplicate repair')
            bank[x] = w
    require(len(bank)==283,'repair total')
    return bank


def proof(d):
    src = """import Fto.Lower.FamilyWaveOffsets
namespace Fto.Lower.FamilyWaveOffsets
open Sliced FamilyWaveDual
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
"""
    for k,g in enumerate(books(d)):
        n = 10+k
        def cols(j,width):
            path = (bytes(pair[j]).ljust(width,bytes([255])) for pair in g)
            return '['+',\n'.join(packed(col) for col in zip(*path))+']'
        src += f"""
def group{n} : Book := ⟨{len(g)}, {cols(0,n)}, {cols(1,12)}⟩
theorem valid{n} : checked group{n} = true := by decide +kernel
theorem use{n} (i : Fin group{n}.n) (s : State) (cost : within s {23-n})
    (test : agrees (rule group{n} i.val) s) :
    within (run s (rule group{n} i.val).original) 23 :=
  shortcut group{n} valid{n} i s (by decide) cost test
#print axioms use{n}
"""
    src += certificate('repairs',solved(d),23)
    return src+'end Fto.Lower.FamilyWaveOffsets\n'


def lean(d):
    src = proof(d)
    subprocess.run(['lake','build','Fto.Lower.FamilyWaveOffsets'],cwd=ROOT/'lean',check=True)
    p = subprocess.run(['lake','env','lean','-j1','--stdin'],cwd=ROOT/'lean',
                       text=True,input=src,capture_output=True)
    log = p.stdout+p.stderr
    print(log[:2000],flush=True)
    wanted = ' '.join(f"'Fto.Lower.FamilyWaveOffsets.{name}' depends on axioms: "
                       "[propext, Classical.choice, Quot.sound]"
                       for name in ('use10','use11','repairs_solved'))
    require(p.returncode==0 and ' '.join(log.split())==wanted, 'Lean verification')
    return sha256(src.encode()).hexdigest()

def rows(d, name, prefix, count):
    results = []
    for line in (d/(name+'.txt')).read_text().splitlines():
        if line.startswith(prefix+' '):
            parts = line.split(' elapsed ')[0].split(' prepared ')[0].split(' built ')[0].split()
            require(len(parts)%2 == 0, 'field pairs')
            results.append(dict(zip(parts[::2], map(int,parts[1::2]))))
    require(len(results)==count, name+' '+prefix)
    return results


def pairs(d):
    counts = {}
    for line in (d/'pairs').read_text().splitlines():
        i,j,shift,n = map(int,line.split())
        require((i,j) in ((0,0),(0,1)) and 0<shift<11520 and 0<n<=15400**2,'pair')
        require((i,j,shift) not in counts,'duplicate shift')
        counts[i,j,shift] = n
    result = rows(d,'pairs0','i',3)
    for mode in ('pairs1','pairs2'):
        for a,b in zip(result,rows(d,mode,'i',3)):
            require(a==dict(b,calls=a['calls']),'pair control')
    for a in result:
        ns = [n for (i,j,_),n in counts.items() if (i,j)==(a['i'],a['j'])]
        require(len(ns)==a['possible'] and len(ns)+a['direct']+a['impossible']==11519,'shift counts')
        require(sum(ns)*576==a['extra'] and max(ns,default=0)*576==a['best'],'palette counts')
    for c in rows(d,'pairs2','control',6):
        require(counts.get((0,c['tier'],c['control']),0)==c['count'],'direct census')
    return result


def summary(d):
    books(d)
    solved(d)
    levels = rows(d,'fast','level',2)
    direct = rows(d,'gen','level',2)
    for k,(a,b) in enumerate(zip(levels,direct)):
        require(a['level']==k and dict(a,joins=b['joins'])==b,'join control')
        a['direct_joins'] = b['joins']
    for key,n in [('side',2),('cells',1),('masks',1)]:
        require(rows(d,'repeat',key,n)==rows(d,'check',key,n if key!='side' else 4)[:n], 'index')
    palettes = rows(d,'check','checked',1)[0]
    require(palettes['palettes']==369600**2,'colour pairs')
    tiers = rows(d,'check','tier',2)
    require(rows(d,'audit','suffixes',1)[0]['suffixes']==933120,'suffixes')
    groups = rows(d,'repeat','blocks',2)
    filtered = rows(d,'closed','tested',2)
    audits = rows(d,'audit','blocks',2)
    baseline = json.loads((SAVED.parent/'slice/result.json').read_text())['groups']
    edges = set()
    for j,(g,a,b) in enumerate(zip(groups,audits,baseline)):
        f = filtered[j]
        require(f['tested']==g['blocks'] and f['lookups']<g['lookups'] and
                all(f[k]==g[k] for k in ('old','new','starts')),'filtered counts')
        part = edge_orbits(TOKENS[j])
        require(len(part)==81 and all(n==576 and m==1 for (_,n),m in part.items())
                and edges.isdisjoint(part),'edge orbits')
        edges.update(part)
        require((g['blocks'],g['old'],g['gaps'],g['starts'])==
                (b['total'],b['complete'],b['missing'],b['source']['starts']),'baseline')
        require(g['hits']==g['single']+g['multi']<=g['gaps'],'repairs')
        keys = Counter(row.split()[0] for row in (d/f'anchor{j}').read_text().splitlines())
        require(len(keys)==g['new']==a['blocks'] and min(keys.values())>=2
                and sum(keys.values())==a['anchors'] and len(keys)*933120==a['positions'],'blocks')
        require(a['from12']+a['from13']==a['shortcuts']==len((d/f'answers{j}').read_text().splitlines()),
                'shortcut count')
    totals = {k:sum(g[k] for g in groups) for k in groups[0]}
    require(totals['zero']==json.loads((DUAL/'result.json').read_text())['fixed'],'prior repairs')
    totals.update(complete=totals['old']+totals['new'], remaining=totals['gaps']-totals['hits'])
    return dict(levels=levels, palettes=palettes, masks=rows(d,'check','masks',1)[0],
                tiers=tiers, pairs=pairs(d), groups=groups, filtered=filtered, audits=audits, totals=totals)


def run(d, factors):
    from time import perf_counter
    times = {}
    build(d)
    (d/'physical').write_bytes(projection())

    def compile_tool(name):
        exe = d/name
        subprocess.run(['c++','-O3','-std=c++17','-pthread','-march=native',
                        HERE/(name+'.cpp'),'-o',exe],check=True)
        return exe

    def execute(name,exe,*args):
        start = perf_counter()
        with (d/(name+'.txt')).open('x') as out:
            subprocess.run([exe,d/'model',d/'physical',*args],stdout=out,check=True)
        times[name] = round(perf_counter()-start,4)
        print(name,times[name],flush=True)

    def match(file):
        require((d/file).read_bytes()==(SAVED/file).read_bytes(),file)

    rules = d/'rules'
    anchors = [d/'anchor0',d/'anchor1']
    if factors:
        inputs = [factors/f'g{k}.right' for k in BUCKETS]
        hashes = json.loads((FREE/'result.json').read_text())['factors']
        for i,p in enumerate(inputs):
            require(digest(p)==hashes[p.name], 'factor digest')
            with p.open('rb') as f:
                require(int.from_bytes(f.read(8),'little')==TOKENS[i],'edge input')
        gen = compile_tool('family_wave_offsets')
        execute('fast',gen,rules)
        match('rules')
        execute('gen',gen,d/'control','direct')
        require(rules.read_bytes()==(d/'control').read_bytes(),'control')
    else:
        for p in [rules,*anchors]:
            p.write_bytes((SAVED/p.name).read_bytes())
    pair_tool = compile_tool('family_wave_offsets_pairs')
    for k in range(3):
        execute(f'pairs{k}',pair_tool,rules,d/'pairs',str(k))
        match('pairs')
    require(pairs(d)==pairs(SAVED),'pair comparisons')
    if factors:
        search = compile_tool('family_wave_palette81')
        for name,filtered in [('repeat',False),('closed',True),('closed2',True),('repeat2',False)]:
            execute(name,search,rules,d/'anchor',*inputs,*([d/'pairs'] if filtered else []))
            for p in anchors:
                match(p.name)
            key = 'tested' if filtered else 'blocks'
            require(rows(d,name,key,2)==rows(d,name.rstrip('2'),key,2),'repeat')
    execute('audit',compile_tool('family_wave_offsets_audit'),rules,d/'answers',*anchors)
    execute('check',compile_tool('family_wave_palette81_check'),rules)
    for name in ('answers0','answers1'):
        match(name)
    if factors:
        require(summary(d)==summary(SAVED),'rebuild')
    else:
        for name,prefix,n in [('audit','blocks',2),('check','tier',2),('check','checked',1)]:
            require(rows(d,name,prefix,n)==rows(SAVED,name,prefix,n),'audit totals')
    (d/'timing.json').write_text(json.dumps(times,indent=2)+'\n')


def compare(d,factors):
    """Time the extra pair filter against a scan that already skips singletons."""
    from time import perf_counter
    inputs = [factors/f'g{k}.right' for k in BUCKETS]
    hashes = json.loads((FREE/'result.json').read_text())['factors']
    for p in inputs:
        require(digest(p)==hashes[p.name],'factor digest')
    times = {}
    for name in ('singles','both','both2','singles2'):
        option = d/'pairs' if name.startswith('both') else 'singles-only'
        start = perf_counter()
        with (d/(name+'.txt')).open('x') as out:
            subprocess.run([d/'family_wave_palette81',d/'model',d/'physical',d/'rules',
                            d/'chosen',*inputs,option],stdout=out,check=True)
        times[name] = round(perf_counter()-start,4)
        for j in range(2):
            require((d/f'chosen{j}').read_bytes()==(SAVED/f'anchor{j}').read_bytes(),'selected blocks')
        for a,b in zip(rows(d,name,'tested',2),rows(SAVED,'closed','tested',2)):
            require(all(a[k]==b[k] for k in ('tested','starts','old','new','singles')),'paired totals')
            require(a==b if name.startswith('both') else a['pairs']==0,'filter enabled')
        print(name,times[name],flush=True)
    (d/'comparison.json').write_text(json.dumps(times,indent=2)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,help='new directory for native verification')
    parser.add_argument('--factors',type=Path,help='also regenerate both searches from family_wave_free.py')
    parser.add_argument('--lean',action='store_true',help='kernel-check the rules and final repairs')
    parser.add_argument('--compare',action='store_true',help='also time the singleton-only control')
    args = parser.parse_args()
    require(not args.factors or args.run,'--factors requires --run')
    require(not args.compare or args.factors,'--compare requires --factors')
    result = summary(SAVED)
    require(result==json.loads((SAVED/'result.json').read_text()),'saved totals')
    print(result['totals'],flush=True)
    if args.run:
        run(args.run.resolve(),args.factors)
        if args.compare:
            compare(args.run.resolve(),args.factors)
    if args.lean:
        require(lean(SAVED)==(SAVED/'lean.sha256').read_text().strip(),'Lean source digest')


if __name__=='__main__':
    main()
