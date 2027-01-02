"""Prepare and verify the shared-body native decision, with bounded preflights."""
from array import array
from hashlib import sha256
from pathlib import Path
import argparse,json,os,subprocess,sys,time
HERE=Path(__file__).resolve().parent
H=HERE.parents[1]
sys.path.insert(0,str(H))
from single_target import (read_case,variants,check_solution,signatures,MODEL_SHA,
    setup_model,fmt,action,rotations,group_actions,step,play,solved,undo,frames,inv,require)
from six_lifts import pose
from model import corner_tree
from six_mixed_witnesses import rename_back,unpack
from six_mixed import action as act

GROUPS={'03':['B03','B04','B06'],'09':['B09','B0a','B0d']}
N=416888
def digest(p):return sha256(p.read_bytes()).hexdigest()
def cases(group):return [HERE/'cases'/(n+'.tsv') for n in GROUPS[group]]
def ordered(group):
    ts=[read_case(p)[1] for p in cases(group)]
    vv=[variants(t) for t in ts]
    maps=[{y[24:]:(y,p) for y,p in v} for v in vv]
    assert all(len(d)==48 for d in maps) and all(set(d)==set(maps[0]) for d in maps)
    return ts,[[d[b] for b in sorted(maps[0])] for d in maps]
def candidate(group):
    ts,v=ordered(group)
    cs=sorted(corner_tree());ci={x:i for i,x in enumerate(cs)}
    prefix=b''.join(rotations)+b''.join(act(p,c) for p,c in group_actions())
    out=bytearray(prefix+ts[0]+bytes([48]))
    for j in range(48):
        ys=[v[k][j][0] for k in range(3)]
        assert all(y[24:]==ys[0][24:] for y in ys)
        out.extend(ys[0])
        for y in ys:
            f=pose(y[:24])
            a=array('H',(ci[b''.join(f[c[i:i+4]] for i in range(0,24,4))] for c in cs))
            assert sorted(a)==list(range(11520)) and sys.byteorder=='little'
            out.extend(a.tobytes())
    return bytes(out)

def recover(group,line,base,a,b):
    fields=line.split()
    assert fields[0]=='meet'
    k,f,key=map(int,fields[1:4]);v,g,h,dl,wl,z,e,j,dr,wr=map(int,fields[4:])
    require(0<=k<3 and 0<=f<N and 0<=key<2**62 and 0<=dl<=base+a and 0<=dr<=base+b
        and z==0 and all(0<=i<576 for i in (g,h,j)),'meeting fields')
    ts,vv=ordered(group);t,p=vv[k][v]
    r,w=unpack(wl,dl);s,u=unpack(wr,dr);G=group_actions()
    def image(y,i):
        pos,c=G[i];return step(c,step(y,pos))
    lhs=image(image(play(step(t,r),w),g),h)
    rhs=image(play(step(solved,s),u),j)
    require(lhs==rhs,'unpacked meeting')
    def inverse(p):return bytes(p.index(i) for i in range(len(p)))
    suffix=rename_back(G[g][0],rename_back(G[h][0],rename_back(inverse(G[j][0]),undo(u))))
    ans=rename_back(p,rename_back(r,w+suffix))
    return k,check_solution(cases(group)[k],ans,2*base+a+b)

def run(group,out,model,first,count,stride,base,a,b,threads,seconds,mode="normal",mask=7):
    require(0<=base<=8 and 0<=a<=4 and 0<=b<=4 and max(a,b)<=base+1 and 1<=threads<=32 and 0<=first<N and 1<=count<=N and stride>=1 and first+(count-1)*stride<N and 2*base+a+b<=21 and 1<=mask<=7,"config")
    out.mkdir(parents=True,exist_ok=False)
    (out/'candidate').write_bytes(candidate(group))
    require(digest(model)==MODEL_SHA,'model digest')
    os.link(model,out/'model') if model.stat().st_dev==out.stat().st_dev else (out/'model').write_bytes(model.read_bytes())
    exe=out/'multi'
    subprocess.run(['c++','-O3','-std=c++17','-march=native','-pthread',str(HERE/'multi_v2.cpp'),'-o',str(exe)],check=True)
    cfg=[base,a,b,threads,mode,first,count,stride,mask]
    start=time.monotonic()
    with (out/'run.log').open('w') as f,(out/'run.err').open('w') as e:
        try:
            v=subprocess.run([str(exe),*map(str,cfg)],cwd=out,stdout=f,stderr=e,timeout=seconds)
            code=v.returncode
        except subprocess.TimeoutExpired:code=124
    status=dict(group=group,config=cfg,exit=code,wall_seconds=round(time.monotonic()-start,3),
        model=MODEL_SHA,candidate=digest(out/'candidate'),engine=digest(exe),
        source={**signatures(),'boundary-b/multi_v2.cpp':digest(HERE/'multi_v2.cpp'),
                'boundary-b/shared_v2.py':digest(HERE/'shared_v2.py')},
        cases={p.name:digest(p) for p in cases(group)},
        files={n:digest(out/n) for n in ('run.log','run.err','buckets.tsv')})
    if code==0:status['verified']=verify(out,status)
    else:status['verified']=dict(status='unknown',reason='native cap or failure')
    (out/'receipt.json').write_text(json.dumps(status,indent=2)+'\n')
    return status

def verify(out,meta):
    group=meta['group'];base,a,b,threads,mode,first,count,stride,initial=meta['config']
    require(meta['exit']==0 and meta['model']==MODEL_SHA and digest(out/'model')==MODEL_SHA,'model')
    require(digest(out/'candidate')==meta['candidate'] and (out/'candidate').read_bytes()==candidate(group),'candidate')
    require(meta['cases']=={p.name:digest(p) for p in cases(group)},'cases')
    require(meta['source']=={**signatures(),'boundary-b/multi_v2.cpp':digest(HERE/'multi_v2.cpp'),
        'boundary-b/shared_v2.py':digest(HERE/'shared_v2.py')},'source')
    require(digest(out/'multi')==meta['engine'] and not (out/'run.err').read_text(),'engine')
    require(meta['files']=={n:digest(out/n) for n in ('run.log','run.err','buckets.tsv')},'output hashes')
    lines=(out/'run.log').read_text().splitlines()
    require(lines[0].split()==['config',*map(str,meta['config'])],'config')
    setup=next(l.split() for l in lines if l.startswith('setup '))
    require(int(setup[1])==48,'orientation count')
    from single_target import LAYERS
    layers=[int(l.split()[2]) for l in lines if l.startswith('layer ')]
    require(layers==LAYERS[:base+1],'layers')
    totals=next(l.split() for l in lines if l.startswith('totals '))
    from single_target import NORMAL
    def mass(n):return sum(LAYERS[:base+1])*(1+(NORMAL[n] if n else 0))
    require(list(map(int,totals[1:4]))==[N,48*mass(a),mass(b)],'mass')
    hits={}
    for l in lines:
        if l.startswith('meet '):
            k,w=recover(group,l,base,a,b);require(k not in hits,'duplicate hit');hits[k]=w
    finish=lines[-1].split();require(finish[0]=='finish','finish')
    remaining,done,nl,nr=map(int,finish[1:5])
    require(not remaining or done==count,'incomplete bucket range')
    require(remaining==initial-sum(1<<k for k in hits) and all(initial>>k&1 for k in hits),'remaining')
    seen=[set() for _ in range(3)];sl=[0]*3;sr=[0]*3;al=ar=0
    for l in (out/'buckets.tsv').read_text().splitlines():
        f,k,bl,br,al0,ar0=map(int,l.split())
        require(0<=k<3 and f in range(first,first+count*stride,stride) and f not in seen[k],'bucket')
        seen[k].add(f)
        require(bl>=0 and br>=0 and (al0==ar0==0 if not bl*br else al0==bl and ar0>=br and ar0%br==0),'incidence')
        sl[k]+=bl;sr[k]+=br;al+=al0;ar+=ar0
    require((al,ar)==(nl,nr),'receipt mass')
    expected=set(range(first,first+count*stride,stride))
    for k in range(3):
        if initial>>k&1 and k not in hits:require(seen[k]==expected,'incomplete target')
        if initial>>k&1 and k not in hits and count==N:require((sl[k],sr[k])==(48*mass(a),mass(b)),'global mass')
        if not initial>>k&1:require(not seen[k],'inactive target')
    status='conditional_exclusion' if remaining and count==N else 'partial' if remaining else 'witnesses'
    return dict(status=status,depth=2*base+a+b,remaining=remaining,completed_buckets=done,
        checked=[len(s) for s in seen],hits={str(k):v for k,v in hits.items()},
        declared_global=[48*mass(a),mass(b)],actual_visits=[al,ar])

def main():
    p=argparse.ArgumentParser()
    p.add_argument('command',choices=['run','verify'])
    p.add_argument('group',choices=GROUPS)
    p.add_argument('out',type=Path)
    p.add_argument('--model',type=Path)
    p.add_argument('--mode',choices=['normal','replay'],default='normal')
    p.add_argument('--mask',type=int,default=7)
    for name,default in [('first',0),('count',32),('stride',13027),('base',8),('a',2),('b',3),('threads',2),('seconds',240)]:
        p.add_argument('--'+name,type=int,default=default)
    a=p.parse_args();out=a.out.resolve()
    if a.command=='verify':
        meta=json.loads((out/'receipt.json').read_text())
        require(meta['group']==a.group,'group')
        result=verify(out,meta);require(result==meta['verified'],'result')
    else:
        require(a.model is not None,'model required')
        result=run(a.group,out,a.model.resolve(),a.first,a.count,a.stride,a.base,a.a,a.b,a.threads,a.seconds,a.mode,a.mask)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
