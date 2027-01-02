"""Build, compare and audit shared-centre products. Run from lower/h200."""
from collections import Counter
from gzip import compress,decompress
from hashlib import sha256
from pathlib import Path
import argparse,filecmp,json,subprocess,tempfile

from extend23 import check, inverse, rename
from family_wave_join import projection
from family_wave_names import DATA, kernel
from family_wave_product_check import audit,shape
from model import ROOT, allow, frames, group_actions, moves, play, require, rotations, solved, step, undo
from run import parse

HERE=Path(__file__).resolve().parent
SAVED=HERE/'results/family-wave/product'
INPUTS=['inputs','shared','pos','pospairs']


def build(d):
    d.mkdir(parents=True)
    for name in INPUTS:
        (d/name).write_bytes((SAVED/name).read_bytes())
    (d/'model').write_bytes(DATA)
    (d/'physical').write_bytes(projection())
    for name,src in [('product','product'),('fast','product_fast'),('union','union'),
                     ('stream','product_stream'),('surv','survivors'),('audit','product_audit'),
                     ('fused','survivors')]:
        flags=['-DWAVE_MARKERS'] if name=='fused' else []
        subprocess.run(['c++','-std=c++17','-O3','-march=native',*flags,HERE/f'family_wave_{src}.cpp',
                        '-o',d/name],check=True)
    def run(log,exe,*args):
        print(log,flush=True)
        with (d/log).open('xb') as f:
            subprocess.run([d/exe,*args],cwd=d,stdout=f,input=DATA,check=True)
    run('generate','product','inputs','pairs')
    run('fast.log','fast','inputs','pairs2')
    run('gates','union','inputs','pairs','22')
    run('pos.log','union','pos','pospairs','22')
    run('stream.log','stream','inputs','2','picks')
    audit(d,2)
    run('fastpicks.log','surv','inputs','2','--lanes','fastpicks')
    run('surv.log','surv','inputs','2','survivors','survivors.tsv')
    for i in [0,1,3,4,5,2]:
        run(f'gate{i}.log','surv','inputs',str(i),'--four',f'g{i}')
        run(f'audit{i}.log','audit','inputs',str(i),'physical',f'g{i}')
    run('shared.log','surv','shared','--shared','--four','r')
    for i in range(6):
        run(f'shared{i}.audit','audit','shared',str(i),'physical',f'r{i}')
    run('optimized.log','fused','inputs','2','survivors','optimized.tsv')
    run('fpick.log','fused','inputs','2','--lanes','fpick')
    run('markers.log','fused','shared','--shared','--four','m')


def record(line):
    s,_,h=line.partition(' hist ')
    w=s.split()
    result={k:(int(v) if v.isdigit() else float(v)) for k,v in zip(w[::2],w[1::2],strict=True)}
    if h:
        result['hist']={a:int(b) for a,b in (x.split(':') for x in h.split())}
    return result


def factors(path):
    with path.open() as f:
        for i,line in enumerate(f):
            j,n,m=map(int,line.split())
            require(j==i,'order')
            yield sorted(next(f) for _ in range(n)),sorted(next(f) for _ in range(m))


def proof(data,query):
    root,p,mid,_,_=query.split()
    base=solved[:24]+bytes.fromhex(root)
    middle=solved[:24]+bytes.fromhex(mid)
    require(play(base,parse(p))[24:]==middle[24:],'setup replay')
    require(len({g for g,c in group_actions() if shape(step(base,g))==shape(base)})==1,'symmetry')
    states={};reverse={};bodies={};paths=set()
    for line in data.decode().splitlines():
        i,a,b,f,x=line.split()
        u,v=parse(a),parse(b)
        w=u+v;x=bytes.fromhex(x);f=int(f)
        require(0<=f<12 and len(u)==14 and len(v)<=9 and all(
            allow[16*m+n] for s in [u,v] for m,n in zip(s,s[1:])),'length or order')
        require((a,b) not in paths,'duplicate path')
        paths.add((a,b))
        require(shape(x)==shape(base) and shape(play(x,u))==shape(middle),'triple patterns')
        require(all(x[base.index(k)]==k for k in (36,37)),'representative')
        require(check(x,w)==frames[f],'witness')
        require(bodies.setdefault(int(i),x[24:])==x[24:],'body')
        t=inverse(rotations[f]);y=step(play(solved,w),t);z=rename(t,undo(w))
        require(check(y,z)==step(solved,t),'reverse')
        for bank,row,solution in [(states,x,w),(reverse,y,z)]:
            if row not in bank or (len(solution),solution)<(len(bank[row]),bank[row]):
                bank[row]=solution
    require(sorted(bodies.values())==[bodies[i] for i in range(len(bodies))] and
            len(set(bodies.values()))==len(bodies),'ordered bodies')
    target=[solved[:24]]+[step(solved,m)[:24] for m in moves[:3]]
    counts=[sum(all(c+body in states for c in target[:n]) for body in bodies.values())
            for n in [2,3,4]]
    require(counts==[48,1,0],'probe counts')
    sizes=Counter(x[24:] for x in states)
    with tempfile.TemporaryDirectory() as w:
        lean=kernel(Path(w),states,reverse)
    return dict(sha256=sha256(data).hexdigest(),lean_sha256=lean,paths=len(paths),
                bodies=len(bodies),states=len(states),reverse_states=len(reverse),
                hist={str(k):v for k,v in sorted(Counter(sizes.values()).items())})


def result(d):
    def lines(path):
        return (d/path).read_text().splitlines()
    def last(path):
        return record(lines(path)[-1])
    def summary(log,auditlog):
        s=record(log);a=last(auditlog)
        require(all(k=='audit_ms' or s[k]==v for k,v in a.items()),'physical audit')
        s['audit_ms']=a['audit_ms']
        return s
    def opening(path):
        rows=[l.split() for l in lines(path)[:-1]]
        a={r[1]:int(r[3]) for r in rows}
        require(len(rows)==len(a)==208 and sum(a.values())==last(path)['total'],'openings')
        return a
    require(all((d/k).read_bytes()==(SAVED/k).read_bytes() for k in INPUTS),'fixture')
    data=dict(input_sha256={k:sha256((d/k).read_bytes()).hexdigest() for k in INPUTS})
    for a,b in zip(factors(d/'pairs'),factors(d/'pairs2'),strict=True):
        require(a==b and all(len(v)==len(set(v)) for v in a),'factor lists')
    data['control']=last('pos.log')
    require(data['control']['both']==1,'positive control')
    data['small']=[record(l) for l in lines('gates')]
    data['generate']=[record(l) for l in lines('generate')]
    data['ranked']=[record(l) for l in lines('fast.log')]
    data['blocks']=[]
    for i,s in enumerate(data['small']):
        a=summary(lines(f'gate{i}.log')[-1],f'audit{i}.log')
        key=lines('inputs')[i].split()[1][:2]
        require(opening(f'gate{i}.log')[key]==s['prefixes'],'control prefix count')
        a['tails']=s['tails']
        require(max(map(int,s['hist']))<=s['bound']<11520,'ceiling')
        data['blocks'].append(a)
    data['shared']=[summary(l,f'shared{i}.audit') for i,l in enumerate(lines('shared.log')[:-1])]
    data['combined']=last('shared.log')
    require((d/'g2').read_bytes()==(d/'r0').read_bytes(),'shared control')
    masks={};single=set()
    for i in range(6):
        local={}
        with (d/f'r{i}').open('rb') as f:
            for line in f:
                j,_,_,_,x=line.split()
                masks[x[48:]]=masks.get(x[48:],0)|(1<<int(j))
                if int(j)<2:
                    local[x[48:]]=local.get(x[48:],0)|(1<<int(j))
        single.update(b for b,v in local.items() if v==3)
    for k,m in [('first',1),('second',2),('third',4),('fourth',8),('both',3),('three',7),('four',15)]:
        require(sum(v&m==m for v in masks.values())==data['combined'][k],'combined masks')
    data['combined']['pair_from_one_route']=len(single)
    data['combined']['pair_only_across_routes']=data['combined']['both']-len(single)
    data['markers']=[record(l) for l in lines('markers.log')[:-1]]
    data['merged_markers']=last('markers.log')
    for i,(old,new) in enumerate(zip(data['shared'],data['markers'],strict=True)):
        require(filecmp.cmp(d/f'r{i}',d/f'm{i}',shallow=False),'marker receipts')
        require(all(old[k]==v for k,v in new.items() if k!='retained' and not k.endswith('_ms')),
                'marker counts')
    require(all(data['combined'][k]==v for k,v in data['merged_markers'].items()
                if k!='elapsed_ms'),'cross-route totals')
    data['walk']=last('stream.log')
    data['corner_index']=last('fastpicks.log')
    data['corner_markers']=last('fpick.log')
    require(filecmp.cmp(d/'fastpicks',d/'fpick',shallow=False),'corner markers')
    data['targeted']=last('surv.log')
    data['edge_filter']=last('optimized.log')
    require(filecmp.cmp(d/'survivors.tsv',d/'optimized.tsv',shallow=False),'edge filter')
    data['audit']=json.loads((d/'audit.json').read_text())
    for name in ['fastpicks.log','gate2.log','surv.log','optimized.log','fpick.log']:
        require(opening('stream.log')==opening(name),'split counts')
    original=sorted((d/'picks').read_bytes().splitlines())
    require(original==sorted((d/'fastpicks').read_bytes().splitlines())==
            sorted(s for s in (d/'g2').read_bytes().splitlines() if s[0] in b'01'),'probe paths')
    raw=(d/'survivors.tsv').read_bytes()
    data['proof']=proof(raw,lines('inputs')[2])
    require(data['proof']['hist']==data['targeted']['hist'],'histogram')
    (d/'verified.tsv.gz').write_bytes(compress(raw,mtime=0))
    (d/'product.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data['proof'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    opts=p.add_mutually_exclusive_group()
    opts.add_argument('--audit',action='store_true')
    opts.add_argument('--replay',action='store_true')
    a=p.parse_args()
    d=a.folder.resolve()
    if a.replay:
        data=json.loads((d/'product.json').read_text())
        require(all(sha256((d/k).read_bytes()).hexdigest()==data['input_sha256'][k]
                    for k in INPUTS),'input digest')
        info=proof(decompress((d/'verified.tsv.gz').read_bytes()),(d/'inputs').read_text().splitlines()[2])
        require(info==data['proof'],'receipt')
        print(info)
    else:
        if not a.audit:build(d)
        result(d)


if __name__=='__main__':main()
