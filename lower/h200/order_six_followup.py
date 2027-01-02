"""Positive-only follow-up to the 512-case order-six screen.

Run the short screen once per unclassified inverse pair or singleton.
Replay any returned word and its actual inverse partner in both models.
"""
import argparse
from collections import Counter
import subprocess
from pathlib import Path

from cpu_assist import checked, position
from inverse_six_test import partners, transfer
from model import require
from order_six import audit, targets, pilot, ROOT, realize, fmt

DEEP = (30,34,1136,26,1,7,430)


def plan(q):
    done=pilot(q)
    links=partners(q)
    require(not set(DEEP)&done.keys(),'pilot overlap')
    keys=[i for i,(j,_) in sorted(links.items()) if i<=j and i not in done]
    require(len(keys)==242,'changed inverse list')
    for i,(j,_) in links.items():
        require((i in done)==(j in done),'missing inverse transfer')
    return done,links,[(200,i) for i in keys if i not in DEEP]+[(5000,i) for i in DEEP]


def screen(q,jobs,binary,out,tables='--in-memory'):
    with out.open('x') as f:
        for ms in sorted({m for m,i in jobs}):
            cases=[i for m,i in jobs if m==ms]
            with subprocess.Popen([str(binary.resolve()),str(tables),'2',str(ms)],
                    stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
                require(proc.stdout.readline().strip()=='ready','solver startup')
                for k,i in enumerate(cases):
                    x=q[i]
                    base=realize(x)
                    key=x[:24].hex()
                    raw=position(base,key)
                    print(raw,file=proc.stdin,flush=True)
                    received,word=proc.stdout.readline().rstrip('\n').split('\t')
                    require(received==raw,'stale reply')
                    if word:
                        w=checked(base,key,raw,word)[key]
                        print(i,x.hex(),fmt(w),sep='\t',file=f,flush=True)
                    if ms>200 or k%50==0:
                        print(ms,k+1,len(cases),i,bool(word),flush=True)
                proc.stdin.close()
                require(proc.wait()==0,'solver failed')


def replay(q,done,links,jobs,path):
    direct=audit(q,path.read_text().splitlines())
    require(direct.keys()<={i for _,i in jobs},'unplanned row')
    derived=[]
    for i,w in direct.items():
        if i in links and links[i][0]!=i:
            j,v=transfer(q,i,w,links[i])
            derived.append(f'{j}\t{q[j].hex()}\t{fmt(v)}')
    extra=audit(q,derived)
    require(not (extra.keys()&direct.keys() or done.keys()&(direct.keys()|extra.keys())),'overlap')
    return direct,extra


def combined(q,verbose=False):
    """Recheck every supplied word before union, including overlaps."""
    import gzip
    done,links,jobs=plan(q)
    direct,inv=replay(q,done,links,jobs,ROOT/'order-six-followup.tsv')
    all_rows=dict(done)
    if verbose:print('pilot',len(done))
    for name in ('six_pairs','six_alternate','six_fixed','six_two','six_triples'):
        path=Path(__file__).with_name(name+'.tsv.gz')
        with gzip.open(path,'rt') as f:
            rows=audit(q,f)
        if verbose:print(path.name,len(rows),'new',len(rows.keys()-all_rows.keys()))
        for i,w in rows.items():
            if i not in all_rows or len(w)<len(all_rows[i]):all_rows[i]=w
    for name,rows in [('follow-up',direct),('inverse',inv)]:
        if verbose:print(name,len(rows),'new',len(rows.keys()-all_rows.keys()))
        for i,w in rows.items():
            if i not in all_rows or len(w)<len(all_rows[i]):all_rows[i]=w
    deep=audit(q,(ROOT/'1136.tsv').read_text().splitlines())
    require(set(deep)=={1136} and 1136 not in all_rows,'unexpected long trial')
    all_rows.update(deep)
    if verbose:print('long trial',len(deep))
    paired=audit(q,(ROOT/'six-pair-22.tsv').read_text().splitlines())
    require(set(paired)=={31,32} and not paired.keys()&all_rows.keys(),'paired witness overlap')
    all_rows.update(paired)
    if verbose:print('two streamed layers',len(paired))
    from six_witnesses import samples
    sampled=samples(q)
    require(not sampled.keys()&all_rows.keys(),'sample overlap')
    all_rows.update(sampled)
    if verbose:print('sampled',len(sampled))
    from six_half_witnesses import samples as half_samples
    half=half_samples(q)
    require(not half.keys()&all_rows.keys(),'half-graph overlap')
    all_rows.update(half)
    if verbose:print('half graph',len(half))
    from six_mixed_witnesses import samples as mixed_samples
    mixed=mixed_samples(q)
    require(not mixed.keys()&all_rows.keys(),'mixed sample overlap')
    all_rows.update(mixed)
    if verbose:print('mixed',len(mixed))
    from six_multi_witnesses import samples as multi_samples
    multi=multi_samples(q)
    require(not multi.keys()&all_rows.keys(),'multi sample overlap')
    all_rows.update(multi)
    if verbose:print('multi',len(multi))
    from six_axis_witnesses import samples as axis_samples
    axis=axis_samples(q)
    require(not axis.keys()&all_rows.keys(),'axis sample overlap')
    all_rows.update(axis)
    if verbose:print('axis',len(axis))
    # Inverting a word is safe only for rows with unique inverse colouring.
    transfers=[]
    for i,w in all_rows.items():
        if i in links and links[i][0] not in all_rows:
            j,v=transfer(q,i,w,links[i])
            transfers.append(f'{j}\t{q[j].hex()}\t{fmt(v)}')
    more=audit(q,transfers)
    require(not more.keys()&all_rows.keys(),'repeated inverse class')
    all_rows.update(more)
    require(all((i in all_rows)==(j in all_rows) for i,(j,_) in links.items()),'inverse closure')
    if verbose:print('additional transfers',len(more))
    if verbose:print('unique',len(all_rows),'remaining',len(q)-len(all_rows))
    return all_rows


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--helper',type=Path)
    parser.add_argument('--tables',type=Path,help='existing pruning tables to avoid rebuilding')
    parser.add_argument('--file',type=Path,default=ROOT/'order-six-followup.tsv')
    parser.add_argument('--remaining',type=Path,help='write only unaudited cases to a fresh TSV')
    args=parser.parse_args()
    if args.remaining and args.helper:parser.error('finish screening before exporting')
    q=targets()
    if args.remaining or (not args.helper and args.file==ROOT/'order-six-followup.tsv'):
        known=combined(q,True)
        if not args.remaining: raise SystemExit(0)
        with args.remaining.open('x') as f:
            for i,x in enumerate(q):
                if i not in known:
                    print(i,x.hex(),sep='\t',file=f)
        raise SystemExit(0)
    done,links,jobs=plan(q)
    print('scheduled',Counter(m for m,i in jobs),flush=True)
    if args.helper:screen(q,jobs,args.helper,args.file,args.tables or '--in-memory')
    a,b=replay(q,done,links,jobs,args.file)
    print('direct',len(a),'inverse',len(b),'deep hits',sorted(set(a)&set(DEEP)))
    print('remaining after only pilot and this trial',len(q)-len(done)-len(a)-len(b))
