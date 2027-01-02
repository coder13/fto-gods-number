"""Single-worker masked stream shared by independent mixed partitions."""
from pathlib import Path
from array import array
from collections import defaultdict
from tempfile import TemporaryDirectory
import argparse,subprocess
from six_mixed_groups import perm,partition,mul,ID
from six_mixed_batch import model,action,group_actions,rotations,rows,write_group,opportunities,combined
from six_mixed_witnesses import GROUP,HITS,unpack,rename_back
from model import require,frames,step,play,solved,undo
from order_six import audit,fmt,targets
HERE=Path(__file__).resolve().parent

def identify(q,ids):
    t=q[ids[0]]
    a=t[36:]
    beta=next(perm(a,q[i][36:]) for i in ids if q[i][36:]!=a)
    gamma=mul(beta,beta)
    require(mul(beta,gamma)==ID,'not a cycle')
    require({perm(a,q[i][36:]) for i in ids}=={ID,beta,gamma},'inconsistent maps')
    require(all(q[i][24:36]==t[24:36] for i in ids),'edge mismatch')
    return t[24:36],min(beta,gamma)

def groups(q):
    bins=defaultdict(list)
    for i,x in enumerate(q):
        if opportunities(x)>1:
            bins[x[24:36],partition(x[36:])].append(i)
    out=defaultdict(list)
    for ids in bins.values():
        if len(ids)==18:
            out[identify(q,ids)].append(ids)
    for v in out.values():v.sort(key=sum,reverse=True)
    return out

def describe(q,done):
    for key,parts in groups(q).items():
        idle=[v for v in parts if not set(v)&done.keys()]
        print(key[0].hex(),key[1].hex(),len(parts),len(idle),'first IDs',[v[0] for v in idle[:8]])

def orient(q,ids,beta):
    start=q[ids[0]][36:]
    powers=(ID,beta,mul(beta,beta))
    return sorted(ids,key=lambda i:powers.index(perm(start,q[i][36:])))

def options(q,done,width,nbatches):
    pools=groups(q)
    control=identify(q,GROUP)
    batches=[]
    for j in sorted(pools,key=lambda k:sum(pools[k][0]),reverse=True):
        valid=[v for v in pools[j] if not set(v)&done.keys()]
        batches.extend(valid[k:k+width] for k in range(0,len(valid)-width+1,width))
    batches.sort(key=lambda bb:sum(sum(ids) for ids in bb),reverse=True)
    chosen=batches[:nbatches]
    require(len(chosen)==nbatches,'too few open batches')
    ref=[list(GROUP)]+[ids for ids in pools[control] if not set(ids)&done.keys()][:min(width,4)-1]
    return [ref]+chosen

def validate(q,words):
    records=[]
    for line in words:
        i,k,l,g,left,right=map(int,line.split())
        require(0<=i<len(q) and (k,l)==(11,12) and 0<=g<len(group_actions()),'metadata')
        r,w=unpack(left,k)
        s,z=unpack(right,l)
        a,b=group_actions()[g]
        mid=play(step(q[i],r),w)
        require(step(b,step(mid,a))==play(step(solved,s),z),'midpoint')
        word=rename_back(r,w+rename_back(a,undo(z)))
        require(play(q[i],word) in frames,'route')
        records.append(f'{i}\t{q[i].hex()}\t{fmt(word)}')
    hits=audit(q,records)
    return hits,''.join(s+'\n' for s in records)

def verify(q,path):
    import json
    manifest=json.loads((path/'manifest.json').read_text())
    plan=manifest['batches']
    require(2<=len(plan)<=32 and plan[0][0]==list(GROUP),'missing control')
    require(all(1<=len(batch)<=8 for batch in plan),'bad partition width')
    require(0<=manifest['skip']<416888 and 0<manifest['limit']<=416888,'bad range')
    controls,_=validate(q,(path/'controls').read_text().splitlines())
    require(controls.keys()==HITS,'control replay')
    selection=set()
    for batch in plan[1:]:
        require(len({identify(q,part) for part in batch})==1,'bad batch')
        for v in batch:
            require(len(v)==len(set(v))==18 and all(0<=i<len(q) for i in v) and not set(v)&(selection|set(GROUP)),'overlap')
            selection.update(v)
    raw,tsv=validate(q,(path/'matches').read_text().splitlines())
    require(raw.keys()<=selection and (path/'words.tsv').read_text()==tsv,'incorrect evidence')
    return raw

def work(q,done,dest,width=4,nbatches=2,limit=128,skip=0,frozen=None,blocked=False,defer=False):
    import json,os
    batches=options(q,done,width,nbatches) if frozen is None else frozen
    print('selection',[[v[0] for v in b] for b in batches],flush=True)
    with TemporaryDirectory(dir=HERE,prefix='six_multi_') as name:
        tmp=Path(name)
        exe=tmp/'multi'
        flags=['-DSIX_MULTI_BLOCK'] if blocked else []
        if defer:flags.append("-DSIX_MULTI_DEFER")
        subprocess.run(['c++',*flags,'-std=c++17','-O3','-march=native','-pthread',HERE/'six_multi.cpp','-o',exe],check=True,env=dict(os.environ,TMPDIR=name))
        _,cs=model(tmp)
        with (tmp/'model').open('ab') as f:
            f.write(b''.join(rotations))
            f.write(b''.join(action(a,b) for a,b in group_actions()))
            array('I',[len(batches)]).tofile(f)
            for batch in batches:
                array('I',[len(batch)]).tofile(f)
                key=identify(q,batch[0])
                for ids in batch:
                    require(identify(q,ids)==key,'incompatible partition')
                    write_group(f,rows(q,orient(q,ids,key[1])),cs)
        log=[]
        with subprocess.Popen([exe,str(skip),str(limit)],cwd=tmp,stdout=subprocess.PIPE,text=True) as stream:
            for line in stream.stdout:
                log.append(line);print(line,end='',flush=True)
            require(stream.wait()==0,'worker failed')
        raw=(tmp/'matches').read_text()
        ctrl=(tmp/'controls').read_text()
        require(HITS<=validate(q,ctrl.splitlines())[0].keys(),'missing reference hits')
        got,tsv=validate(q,raw.splitlines())
        if frozen is None:require(not got.keys()&done.keys(),'previously solved')
    dest.mkdir()
    (dest/'controls').write_text(ctrl)
    (dest/'matches').write_text(raw)
    (dest/'words.tsv').write_text(tsv)
    (dest/'run.log').write_text(''.join(log))
    (dest/'manifest.json').write_text(json.dumps(dict(batches=batches,skip=skip,limit=limit,blocked=blocked,defer=defer),indent=2)+'\n')
    require(verify(q,dest)==got,'evidence')
    print('verified',len(got),sorted(got),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--width',type=int,choices=range(2,9),default=4)
    parser.add_argument('--batches',type=int,choices=range(1,17),default=2)
    parser.add_argument('--take',type=int,default=128)
    parser.add_argument('--skip',type=int,default=0)
    parser.add_argument('--blocked',action='store_true')
    parser.add_argument('--defer',action='store_true')
    replay=parser.add_mutually_exclusive_group()
    replay.add_argument('--verify',action='store_true')
    replay.add_argument('--reproduce',type=Path,metavar='ARCHIVE')
    args=parser.parse_args()
    q=targets()
    if args.verify:
        print('verified',sorted(verify(q,args.dest)))
    elif args.reproduce:
        import json
        require(not args.dest.exists(),'fresh output path needed')
        prior=verify(q,args.reproduce)
        spec=json.loads((args.reproduce/'manifest.json').read_text())
        spec['frozen']=spec.pop('batches')
        work(q,{},args.dest,**spec)
        require(prior==verify(q,args.dest),'changed replay result')
        for name in ('controls','matches','words.tsv'):
            require((args.dest/name).read_bytes()==(args.reproduce/name).read_bytes(),'changed '+name)
    else:
        require(not args.dest.exists() and 0<args.take<=416888 and 0<=args.skip<416888,'fresh path and range')
        work(q,combined(q),args.dest,args.width,args.batches,args.take,args.skip,blocked=args.blocked,defer=args.defer)
