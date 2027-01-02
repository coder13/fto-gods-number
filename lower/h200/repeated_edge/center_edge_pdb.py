"""Build and assess joint edge/centre projections on frozen solution paths."""
import argparse, array, csv, gzip, hashlib, json, struct, subprocess, tarfile, tempfile, time
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from global_checker_center_pair import partitions, graph, project, AS, BS
from global_checker_cost_pdb import edge_graph, corner_graph, distances
from model import frames, moves, play, require

HERE=Path(__file__).resolve().parent

def write_graph(path, edges, centres, goals):
    with path.open('wb') as f:
        f.write(struct.pack('<III',len(edges),len(centres),len(goals)))
        for graph_ in (edges,centres):
            for row in graph_:f.write(struct.pack('<16H',*row))
        for e,c in goals:f.write(struct.pack('<II',e,c))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--samples',type=int,default=256)
    a=p.parse_args()
    if a.output.exists() or not 1<=a.samples<=24937:p.error('fresh output and valid sample count required')
    start=time.perf_counter()
    rows=partitions();edge_ids,flat,edge_goals,ep=edge_graph(3)
    edges=[tuple(flat[i:i+16]) for i in range(0,len(flat),16)]
    ed=distances(flat,edge_goals,[1]*16)
    edge_project=lambda x:edge_ids[ep(x)]
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'center_edge_pdb.cpp'),
                        '-o',str(d/'build')],check=True)
        tables=[];summaries=[];projections=[];center_d=[]
        for name,sites in [('A',AS),('B',BS)]:
            centre,ids=graph(rows,sites)
            cp=lambda x,sites=sites,ids=ids:ids[project(x,sites)]
            goals=sorted(set((edge_project(f),cp(f)) for f in frames))
            for f in frames:
                for m in range(16):
                    y=play(f,[m])
                    require((edges[edge_project(f)][m],centre[cp(f)][m])==
                            (edge_project(y),cp(y)),'physical projection')
            write_graph(d/'input',edges,centre,goals)
            info=json.loads(subprocess.check_output([d/'build',d/'input',d/'dist'],text=True))
            raw=(d/'dist').read_bytes()
            require(len(raw)==len(edges)*len(centre),'table size')
            info.update(sha256=hashlib.sha256(raw).hexdigest(),goals=len(goals))
            tables.append(raw);summaries.append(dict(palette=name,**info));projections.append(cp)
            # Independent single-palette distances for the comparison.
            ca=array.array('I',(v for row in centre for v in row))
            center_d.append(distances(ca,sorted(set(cp(f) for f in frames)),[1]*16))
        # Existing stronger projections. Pair-centre distances are truncated at
        # seven with sentinel eight because the new tables never exceed eight. For limits <=7
        # the capped values give exact pruning decisions.
        centre_tables=[]; centre_ids=[]
        for sites in (AS,BS):
            g,ids=graph(rows,sites)
            centre_tables.append(g);centre_ids.append(ids)
        cpa=lambda x:centre_ids[0][project(x,AS)]
        cpb=lambda x:centre_ids[1][project(x,BS)]
        goals=sorted(set((cpa(f),cpb(f)) for f in frames))
        write_graph(d/'input',centre_tables[0],centre_tables[1],goals)
        info=json.loads(subprocess.check_output([d/'build',d/'input',d/'dist','7'],text=True))
        centre_pair=(d/'dist').read_bytes()
        require(len(centre_pair)==15400**2,'centre pair size')
        ci,ca,cg=corner_graph()
        ei4,ea4,eg4,ep4=edge_graph(4)
        corner_arcs=[tuple(ca[i:i+16]) for i in range(0,len(ca),16)]
        edge_arcs=[tuple(ea4[i:i+16]) for i in range(0,len(ea4),16)]
        write_graph(d/'input',corner_arcs,edge_arcs,sorted(set(zip(cg,eg4))))
        info2=json.loads(subprocess.check_output([d/'build',d/'input',d/'dist'],text=True))
        corner_edge=(d/'dist').read_bytes()
        require(len(corner_edge)==len(ci)*len(ei4),'corner edge size')
        samples=[]
        with tarfile.open(a.archive) as tar:
            for pair in (0,1,38):
                suffix=f'serial/pair-{pair:02}/verified.tsv.gz'
                matches=[m for m in tar.getmembers() if m.name.lstrip('./').endswith(suffix)]
                require(len(matches)==1,'archive member')
                with tar.extractfile(matches[0]) as raw,gzip.GzipFile(fileobj=raw) as f:
                    for row in csv.DictReader((l.decode() for l in f),delimiter='\t'):
                        samples.append((bytes.fromhex(row['position']),
                                        tuple(int(c,16) for c in row['solution'])))
        # Deterministic spread across the frozen witnesses.
        samples=[samples[i*len(samples)//a.samples] for i in range(a.samples)]
        def bounds(x):
            e=edge_project(x);c=[p(x) for p in projections]
            separate=max(ed[e],*(v[i] for v,i in zip(center_d,c)))
            joint=max(tables[j][e*len(rows)+c[j]] for j in range(2))
            require(joint!=255 and joint>=separate,'admissibility comparison')
            strong=max(separate,centre_pair[cpa(x)*15400+cpb(x)],
                       corner_edge[ci[x[:24]]*len(ei4)+ei4[ep4(x)]])
            return separate,joint,strong
        from operator import itemgetter
        turns=[itemgetter(*m) for m in moves]
        checks=extra=base_pruned=joint_pruned=0;gain_hist={}
        strong_checks=strong_pruned=strong_plus_pruned=strong_extra=0
        for x,w in samples:
            require(len(w)<=23,'witness length')
            s=x
            for k,m in enumerate(w):
                remaining=len(w)-k
                lo,hi,strong=bounds(s)
                require(max(hi,strong)<=remaining,'valid path falsely pruned')
                # Compare sibling pruning at the same remaining depth.
                if remaining<=12:
                    for j,turn in enumerate(turns):
                        if j==m:continue
                        y=bytes(turn(s));b,h,st=bounds(y);limit=remaining-1
                        checks+=1;base_pruned+=b>limit;joint_pruned+=h>limit
                        extra+=b<=limit<h
                        if limit<=7:
                            strong_checks+=1
                            strong_pruned+=st>limit
                            strong_plus_pruned+=max(st,h)>limit
                            strong_extra+=st<=limit<h
                        gain_hist[h-b]=gain_hist.get(h-b,0)+1
                s=bytes(turns[m](s))
            require(s in frames,'witness endpoint')
    result=dict(scope='CPU projected pruning on siblings of frozen verified paths. '
                      'No global coverage or GPU speedup inferred.',
                tables=summaries,named_edges=3,samples=len(samples),siblings=checks,
                separate_pruned=base_pruned,joint_pruned=joint_pruned,
                additional_pruned=extra,gain_histogram=gain_hist,
                strong_baseline=dict(siblings=strong_checks,pruned=strong_pruned,
                    with_joint_pruned=strong_plus_pruned,additional_pruned=strong_extra,
                    center_pair_cap=7,corner_edge_named_edges=4,
                    center_pair_reached=info['reachable'],corner_edge_reached=info2['reachable'],
                    center_pair_sha256=hashlib.sha256(centre_pair).hexdigest(),
                    corner_edge_sha256=hashlib.sha256(corner_edge).hexdigest()),
                seconds=time.perf_counter()-start,
                archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest())
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
