"""Prepare, run and verify one exhaustive regular FTO distance decision."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from audit_rows import physical_maps,physical_play,native_end
from positive import convert,stickers32
from model import (play,step,solved,identity,frames,rotations,group_actions,
                   moves,undo,require,corner_tree)
from six_mixed import action,inv
from six_lifts import pose
from twist_packed import model
from six_mixed_witnesses import rename_back,unpack
HERE=Path(__file__).resolve().parent
N=416888
LAYERS=[1,1,6,56,726,9341,120276,1545965,19855181]
NORMAL=[1,16,208,2688,34752]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def fmt(w):
    return ''.join(format(m,'x')for m in w)

def read_case(file):
    name,h,raw=file.read_text().strip().split('\t')
    require(re.fullmatch(r'[A-Za-z0-9_.-]+',name) and re.fullmatch('[0-9a-f]{120}',h)
            and re.fullmatch('[0-9a-f]+',raw),'TSV id, 120 hex digits, native scramble')
    x=bytes.fromhex(h)
    u=[int(m,16) for m in raw]
    require(play(solved,u)==x and native_end(solved,u)==x,'scramble mismatch')
    s=physical_play(stickers32.SOLVED,u,physical_maps())
    require(convert.project(s)==x,'physical scramble')
    return name,x,u,s

def check_solution(file,w,depth):
    name,x,u,s=read_case(file)
    require(len(w)<=depth and all(0<=m<16 for m in w),'solution exceeds budget')
    f=native_end(x,w)
    y=physical_play(s,w,physical_maps())
    require(play(x,w)==f and f in frames and convert.project(y)==f and
            y in {step(stickers32.SOLVED,r) for r in stickers32.frames()},'physical solution')
    return dict(id=name,state=x.hex(),scramble=fmt(u),solution=fmt(w),turns=len(w),frame=frames.index(f))

def variants(t):
    out={}
    for p,c in group_actions():
        x=step(c,step(t,p))
        if x[24]==24:out.setdefault(x,p)
    require(len(out) in range(1,49),'orientations')
    pure=[c for p,c in group_actions() if p==identity]
    require(len(pure)==12,'pure recolouring')
    def normal(x):
        k,=(a for a in pure if a[x[24]]==24)
        return step(k,x)
    # Each action changes the lifted map V to A V p. Its compensating
    # target is c T A^{-1}. Pure recolouring commutes with all site maps.
    require({normal(step(c,step(t,inv(action(p,c))))) for p,c in group_actions()}==set(out),
            'target closure')
    return sorted(out.items())

def encode(t):
    require(sys.byteorder=='little' and array('H').itemsize==2,'host layout')
    cs=sorted(corner_tree());ci={x:i for i,x in enumerate(cs)}
    v=variants(t)
    data=bytearray(b''.join(rotations)+b''.join(action(p,c)for p,c in group_actions())+t+bytes([len(v)]))
    for y,p in v:
        data.extend(y)
        f=pose(y[:24])
        tbl=array('H',(ci[b''.join(f[c[i:i+4]]for i in range(0,24,4))] for c in cs))
        require(sorted(tbl)==list(range(11520)),'corner action')
        data.extend(tbl.tobytes())
    return bytes(data)

def prepare(root,file):
    _,t,_,_=read_case(file)
    (root/'candidate').write_bytes(encode(t))

def recover(file,line,base,a,b):
    _,x,_,_=read_case(file)
    f,key,v,g,h,dl,wl,z,e,j,dr,wr=map(int,line.split()[1:])
    require(0<=f<N and 0<=key<2**62 and 0<=dl<=base+a and 0<=dr<=base+b,'meeting')
    require(e==z==0 and 0<=v<len(variants(x)) and all(0<=i<576 for i in (g,h,j)),'ties')
    t,p=variants(x)[v]
    r,w=unpack(wl,dl);s,u=unpack(wr,dr)
    G=group_actions()
    def image(y,i):
        pos,c=G[i];return step(c,step(y,pos))
    lhs=image(image(play(step(t,r),w),g),h)
    rhs=image(play(step(solved,s),u),j)
    require(lhs==rhs,'unpacked meeting')
    # Transfer the right inverse across the two independent endpoint ties.
    suffix=rename_back(G[g][0],rename_back(G[h][0],rename_back(inv(G[j][0]),undo(u))))
    ans=rename_back(p,rename_back(r,w+suffix))
    return check_solution(file,ans,base*2+a+b)


MODEL_SHA='18fa93ed998d757e63d214f90a021164755b912419e594690845811365888983'
FILES=['case.tsv','candidate','run.log','run.err','buckets.tsv']
SOURCES=['single_target.cpp','single_target.py','six_lifted_shell.cpp','six_mixed_probe.cpp',
         'twist_packed.cpp','six_incidence_counts.hpp','six_mixed_cycle.hpp','twist_transform.hpp',
         'twist_packed.py','six_mixed.py','six_lifts.py','six_mixed_witnesses.py','model.py',
         'audit_rows.py','../../lean/Fto/Data.lean','../../lean/Fto/Generators.lean',
         '../../upper/convert.py','../../upper/stickers32.py']

def signatures():
    return {name:digest(HERE/name) for name in SOURCES}

def setup_model(root):
    dst=root/'model'
    if not dst.exists():
        with TemporaryDirectory(dir=root) as td:
            model(Path(td))
            require(digest(Path(td)/'model')==MODEL_SHA,'unexpected regenerated model')
            os.replace(Path(td)/'model',dst)
    require(digest(dst)==MODEL_SHA,'model does not match reference')
    return dst

def layout(base,left,right,threads,mode,first,count,stride):
    require(0<=base<=8 and 0<=left<=3 and 0<=right<=4 and max(left,right)<=base+1,'invalid split')
    require(1<=threads<=32 and mode in ('normal','raw','audit','replay'),'invalid mode or threads')
    require(0<=first<N and 1<=stride<=N and 0<count<=N and first+(count-1)*stride<N,'invalid range')
    if mode=='audit':require(base+max(left,right)<=4,'audit is restricted to tiny balls')
    return [base,left,right,threads,mode,first,count,stride]

def verify_run(root,cfg):
    base,a,b,threads,mode,first,count,stride=layout(*cfg)
    name,target,u,_=read_case(root/'case.tsv')
    nv=len(variants(target))
    require((root/'candidate').read_bytes()==encode(target),'candidate encoding differs')
    require((root/'run.err').stat().st_size==0,'native errors')
    lines=iter((root/'run.log').read_text().splitlines())
    def pop(tag,n):
        line=next(lines).split()
        require(len(line)==n+1 and line[0]==tag,'expected '+tag)
        return line[1:]
    require(pop('config',8)==list(map(str,cfg)),'configuration mismatch')
    require(int(pop('setup',2)[0])==nv,'orientation count')
    for i in range(base+1):
        s,m,t=pop('layer',3)
        require(int(s)==i and int(m)==LAYERS[i],'bad frontier')
    def total(n):
        return sum(LAYERS[:base+1])*(1+(0 if n==0 else 16**n if mode=='raw' else NORMAL[n]))
    n,l,r,ml,mr,t=pop('totals',6)
    require((int(n),int(l),int(r))==(N,nv*total(a),total(b)),'wrong global mass')
    if mode=='audit':require(min(map(int,pop('audit',2)))>0,'missing direct audit')
    seen=bytearray(N);dl=dr=sl=sr=rows=0
    with (root/'buckets.tsv').open() as f:
        for row in f:
            idx,built,probes,left,right,_=row.split()
            i,m,q,j,k=map(int,[idx,built,probes,left,right])
            require(i in range(first,first+count*stride,stride) and not seen[i],'unexpected bucket')
            seen[i]=1;rows+=1
            require(0<=m<=int(ml) and 0<=q<=int(mr),'bad workload')
            if m*q:
                require(j==m and k>=q and k%q==0,'unfinished incidence')
            else:require(j==k==0,'nonempty skipped bucket')
            sl+=m;sr+=q;dl+=j;dr+=k
            if rows%1024==0:
                require(list(map(int,pop('progress',4)[:3]))==[rows,dl,dr],'progress receipt')
    last=list(lines)
    require(len(last) in (1,2),'incomplete or trailing run output')
    finish,status,done,ll,rr,seconds,rss=last[-1].split()
    require(finish=='finish' and (int(done),int(ll),int(rr))==(rows,dl,dr),'inconsistent finish')
    result=dict(id=name,target=target.hex(),scramble=fmt(u),depth=base*2+a+b,images=nv,
                completed=rows,declared_left=sl,declared_right=sr,left=dl,right=dr,
                join_seconds=float(seconds),peak_native_rss=int(rss))
    if status=='hit':
        require(len(last)==2 and last[0].startswith('meet '),'missing meeting')
        f=int(last[0].split()[1])
        require(f in range(first,first+count*stride,stride) and not seen[f],'invalid hit bucket')
        result.update(status='witness',**check_solution_fields(recover(root/'case.tsv',last[0],base,a,b)))
    else:
        require(status=='disjoint' and len(last)==1 and rows==count,'partial or interrupted search')
        result['status']='partial'
        if rows==N:
            require((sl,sr)==(int(l),int(r)),'missing global mass')
            result['status']='conditional_exclusion'
    return result

def check_solution_fields(x):
    return {key:x[key] for key in ('solution','turns','frame')}

def seal(root,cfg,exe):
    require((root/'run.exit').read_text().strip()=='0','failed exit')
    require(digest(root/'model')==MODEL_SHA,'wrong model')
    meta=dict(format=1,model=MODEL_SHA,engine=digest(exe),source=signatures(),config=cfg,
              files={n:digest(root/n) for n in FILES+['run.exit']},result=verify_run(root,cfg))
    with (root/'receipt.json').open('x') as f:json.dump(meta,f,sort_keys=True,indent=2)
    return meta

def read_receipt(root):
    meta=json.loads((root/'receipt.json').read_text())
    require(meta['format']==1 and meta['model']==MODEL_SHA and meta['source']==signatures(),'source or model mismatch')
    require(meta['files']=={n:digest(root/n) for n in FILES+['run.exit']},'receipt mismatch')
    require((root/'run.exit').read_text().strip()=='0','failed exit')
    result=verify_run(root,meta['config'])
    require(meta['result']==result,'claimed result differs')
    return meta

def merge(roots):
    seen=bytearray(N);dl=dr=0;common=None
    for root in roots:
        v=read_receipt(root);r=v['result']
        cfg=v['config'];base,a,b,_,mode,start,count,stride=cfg
        key=(r['target'],r['scramble'],base,a,b,mode)
        if common is None:common=key
        require(common==key and r['status']!='witness','incompatible target, split, mode or positive')
        for i in range(start,start+stride*count,stride):
            require(not seen[i],'overlapping ranges')
            seen[i]=1
        dl+=r['declared_left'];dr+=r['declared_right']
    require(all(seen),'uncovered edge buckets')
    def mass(n):
        return sum(LAYERS[:base+1])*(1+(0 if not n else 16**n if mode=='raw' else NORMAL[n]))
    require(dl==r['images']*mass(a) and dr==mass(b),'missing global mass')
    return dict(status='conditional_exclusion',target=r['target'],depth=r['depth'],completed=N,
                declared_left=dl,declared_right=dr)

def run_case(args):
    root=args.out.resolve()
    cfg=layout(args.base,args.left,args.right,args.threads,args.mode,args.first,args.count,args.stride)
    read_case(args.case)
    root.mkdir(parents=True,exist_ok=False)
    (root/'case.tsv').write_bytes(args.case.read_bytes())
    prepare(root,root/'case.tsv')
    if args.model:
        require(digest(args.model)==MODEL_SHA,'wrong model')
        (root/'model').write_bytes(args.model.read_bytes())
    else:setup_model(root)
    exe=root/'single'
    subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread',str(HERE/'single_target.cpp'),
                    '-o',str(exe)],check=True)
    with (root/'run.log').open('w') as f,(root/'run.err').open('w') as g:
        v=subprocess.run([exe,*map(str,cfg)],cwd=root,stdout=f,stderr=g)
    (root/'run.exit').write_text(str(v.returncode)+'\n')
    v.check_returncode()
    seal(root,cfg,exe)
    return read_receipt(root)['result']

def main():
    require(__debug__,'enable Python assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest='command',required=True)
    run=sub.add_parser('run')
    run.add_argument('case',type=Path)
    run.add_argument('--out',type=Path,required=True)
    run.add_argument('--model',type=Path)
    run.add_argument('--mode',choices=['normal','raw','audit','replay'],default='normal')
    for name,d in [('base',8),('left',3),('right',4),('threads',8),('first',0),('count',N),('stride',1)]:
        run.add_argument('--'+name,type=int,default=d)
    sub.add_parser('verify').add_argument('root',type=Path)
    sub.add_parser('merge').add_argument('roots',nargs='+',type=Path)
    args=ap.parse_args()
    if args.command=='run':result=run_case(args)
    elif args.command=='verify':result=read_receipt(args.root)['result']
    else:result=merge(args.roots)
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
