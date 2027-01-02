"""Run independent controls and compare the paired pruning kernels."""
from collections import Counter,defaultdict
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys

from branches import ROOT,HITS,SPLICE,actions,digest,write
from scan import A,ORDER,OPP,HERE,require
from model import moves,rotations
from structure import inv
from template_control import controls

TOTAL = 73920*18480


def build(folder,file,name,*flags):
    subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra',*flags,
                    file,'-o',folder/name],check=True)


def direct():
    # Small independent control. Keep the original site numbers and walk
    # backwards from every frame, with no symmetry or packed bit transfers.
    def act(x,p):
        out = []
        for j,tr in enumerate(x):
            v = tuple(p[i] for i in tr)
            k = v.index(min(v))
            out.append(v[k:]+v[:k] if j<2 else tuple(sorted(v)))
        return tuple(out)
    seed = [ORDER[i:i+3] for i in (6,9,18,21)]
    states = {(act(seed,inv(r)),0,-1) for r in rotations}
    answer = {}
    for d in range(1,5):
        states = {(act(x,m),a+int(i%8 in A),min(i%8,OPP[i%8]))
                  for x,a,last in states for i,m in enumerate(moves)
                  if min(i%8,OPP[i%8])!=last}
        by_count = [defaultdict(set) for _ in range(d+1)]
        for x,a,k in states:
            by_count[a][x].add(k)
        for a,rows in enumerate(by_count):
            c = Counter(len(bits) for bits in rows.values())
            answer[a,d-a] = [TOTAL-len(rows)]+[c[k] for k in range(1,5)]
    return answer


def balanced(folder):
    histograms = []
    timings = {}
    for name,ns in [('balance',48),('rotations',12)]:
        flags = [] if ns==48 else ['-DPAIR_ROTATIONS_ONLY']
        build(folder,HERE/'balance.cpp',name,*flags)
        log = subprocess.check_output([folder/name],input=actions()[:31*(16+ns)]).decode()
        (folder/(name+'.log')).write_text(log)
        hist = {}
        for line in log.splitlines():
            tag,*v = line.split()
            if tag=='axes':
                a,b,*h = map(int,v)
                require(len(h)==5 and sum(h)==TOTAL and (a,b) not in hist,'class mass')
                hist[a,b] = h
            if tag=='time' and v[0]=='12':
                timings[name] = {'seconds':float(v[1])}
            if tag=='peak':
                timings[name]['peak_bytes'] = int(v[0])
        histograms.append(hist)
    hist,rot = histograms
    require(hist==rot and len(hist)==61,'rotation-only check')
    require(all(hist[k]==h for k,h in direct().items()),'direct class check')
    require(hist[6,6]==[0,0,0,0,TOTAL] and hist[5,6][:2]==[0,0],'balanced test')
    rows = [[a,b,*hist[a,b]] for a,b in sorted(hist)]
    return rows,timings


def measured(folder,table_dir):
    # Use the exact dependency revision and compiler profile of the prior
    # pilot. Only the isolated build folder gets a copy of the new driver.
    previous = ROOT/'upper/enrichment24'
    src = folder/'ae'
    src.mkdir(exist_ok=True)
    for f in ('Cargo.toml','Cargo.lock'):
        shutil.copyfile(previous/f,src/f)
    shutil.copyfile(HERE/'ae_probe.rs',src/'probe.rs')
    subprocess.run(['cargo','build','--release','--locked','--jobs','1',
                    '--target-dir',folder/'target','--manifest-path',src/'Cargo.toml'],check=True)
    build(folder,HERE/'pair_probe.cpp','pair_probe')
    write(folder)
    with (folder/'pair.in').open('rb') as f, (folder/'pair.log').open('wb') as out:
        subprocess.run([folder/'pair_probe',folder/'pair.out'],stdin=f,stdout=out,check=True)
    # Separate process so the peak does not include earlier compiles or BFS runs.
    runner = ('import resource, subprocess, sys\n'
              'subprocess.run(sys.argv[1:],check=True)\n'
              'n=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss\n'
              'print("peak",n if sys.platform=="darwin" else 1024*n)')
    with (folder/'ae.log').open('wb') as out:
        subprocess.run([sys.executable,'-B','-c',runner,folder/'target/release/enrich24-probe',
                        table_dir,folder/'ae.in',folder/'ae.out'],stdout=out,check=True)
    build(folder,ROOT/'lower/h200/family_wave_join.cpp','join')
    data = controls(folder)
    (folder/'controls').write_text(''.join(f'{n} {mask} {d}\n' for n,mask,d in data))


def report(folder):
    info = {}
    paths = [SPLICE,HITS]+[folder/name for name in
                            ('cases.tsv','pair.in','ae.in','pair.out','ae.out','controls')]
    hashes = {p.name:digest(p) for p in paths}
    cases = (folder/'cases.tsv').read_text().splitlines()
    ae,pair = [(folder/(name+'.out')).read_bytes() for name in ('ae','pair')]
    require(len(ae)==len(pair)==32*len(cases),'equal batches')
    for name,scores in [('ae',ae),('pair',pair)]:
        metrics = {'ns_per_child_median_min_max':{}}
        layers = []
        for line in (folder/(name+'.log')).read_text().splitlines():
            tag,*v = line.split()
            if tag=='setup':
                metrics['setup_seconds'] = float(v[0])
                metrics['distance_bytes'] = int(v[1])
                metrics['extra_array_bytes' if name=='pair' else 'diameter'] = int(v[2])
            if tag=='peak':
                metrics['peak_bytes'] = int(v[0])
            if tag=='parents':
                require(int(v[0])==len(cases),'parent count')
            if tag=='depth':
                layers.append(int(v[1]))
            if tag=='cost':
                metrics['ns_per_child_median_min_max'][v[0]] = list(map(float,v[1:4]))
                if v[0] in ('12','2'):
                    require(sum(scores)==int(v[4]),'output checksum')
        if name=='pair':
            old = json.loads((HERE/'results.json').read_text())['distances']['48']['layers']
            require(layers==[row[2] for row in old],'distance histogram')
        info[name] = metrics
    triples = iter((folder/'controls').read_text().splitlines())
    rows = defaultdict(Counter)
    for i,line in enumerate(cases):
        tag,rem,_,mask,saved = line.split()
        d = int(rem)
        r = rows[tag,d]
        for m in range(16):
            pos = i*32+2*m
            a,b = ae[pos:pos+2]
            u,v = pair[pos:pos+2]
            require(u<=a<=14 and v<=b<=14 and max(u,v)<=10,'dominance violation')
            if not (int(mask)>>m)&1:
                continue
            r.update(dict(scored=1,pass_pair=max(u,v)<=d,pass_ae_a=a<=d,
                          pass_ae_a_pair=max(a,v)<=d,pass_ae=max(a,b)<=d,
                          extra_rejections=max(a,b)<=d<max(u,v)))
            if (int(saved)>>m)&1:
                r['positive'] += 1
                require(max(a,b)<=d,'lost solution')
            if tag=='template':
                n,bits,named = map(int,next(triples).split())
                require(named>d or max(a,b)<=d,'lost named solution')
                r.update(dict(edge_words=n,pass_triple=bits==255,
                              pass_triple_pair=bits==255 and max(u,v)<=d,
                              pass_triple_ae=bits==255 and max(a,b)<=d,
                              named_solution=named<=d))
    require(next(triples,None) is None,'template count')
    result = dict(sha256=hashes,all_children=len(cases)*16,
                  selected=[dict(group=g,remaining=d,**v) for (g,d),v in sorted(rows.items())])
    return result,info


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder',type=Path,default=ROOT/'data/blocks24/prune')
    p.add_argument('--tables',type=Path,default=ROOT/'data/upper/local-tables')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--counts-only',action='store_true')
    mode.add_argument('--scores-only',action='store_true',
                      help='Regenerate inputs and verify saved logs and scores without the solvers')
    args = p.parse_args()
    folder = args.folder.resolve()
    folder.mkdir(exist_ok=True,parents=True)
    expected = json.loads((HERE/'pruning.json').read_text())['exact']
    if args.scores_only:
        write(folder)
        trial,_ = report(folder)
        require(all(expected[k]==v for k,v in trial.items()),'archived scores changed')
        print('Inputs, per-branch scores and totals agree with the archive.')
        return
    rows,times = balanced(folder)
    exact = {'axis_histograms':rows}
    if not args.counts_only:
        measured(folder,args.tables.resolve())
        trial,perf = report(folder)
        exact.update(trial)
        times.update(perf)
    output = dict(exact=exact,measurement=times)
    file = folder/'pruning.json'
    file.write_text(json.dumps(output,indent=2)+'\n')
    require(all(expected[k]==v for k,v in exact.items()),'archived results changed')
    print('All exact checks passed.',file)


if __name__=='__main__':
    main()
