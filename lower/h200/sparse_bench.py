"""Differential test search-engine patches in disposable source trees.

Default is CPU. --a40 requires an already available, idle A40 with nvcc.
Does not provision hardware, modify stored plans, or publish any receipts.
"""
import argparse
import gzip
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

from model import frames,moves,play,require,solved,stabilizer,tables,undo
from run import HERE,parse,ways


def build(tmp,variant,gpu):
    path=tmp/variant
    unit=path/'lower/h200'
    unit.mkdir(parents=True)
    src=unit/'engine.cu'
    shutil.copyfile(HERE/'engine.cu',src)
    patches=['singleton-hash','midrange']
    if variant in ('center','all'): patches.append('center-polynomial')
    if variant in ('sparse','both','all'): patches.append('sparse-frontiers')
    if variant in ('goal','both','view','all'): patches.append('direct-goal')
    if variant in ('view','all'): patches.append('moved-row')
    if variant in ('packed','all'): patches.append('packed-edge')
    for patch in patches:
        if patch=='packed-edge' and not gpu:
            # Preserve the unpacked key function for a full-size comparison.
            text=src.read_text()
            start=text.index('HD L key(')
            if 'moved-row' in patches: start=text.rindex('template<class R>',0,start)
            key=text[start:text.index('\n}',start)+2]
            (unit/'reference.inc').write_text(key.replace('HD L key(', 'HD L reference('))
        with (HERE/(patch+'.patch')).open('rb') as f:
            subprocess.run(['patch','-p1','--batch','-F0'],cwd=path,stdin=f,check=True)
    text=src.read_text()
    # Count forward dispatches in both builds without changing expansion.
    pos='    void visit(Node* in, U size, U d, bool reverse) {'
    require(text.count(pos)==1,'missing visit')
    text=text.replace(pos,'    L calls=0;\n'+pos+'\n        if (!reverse) ++calls;')
    pos='        flushRows();'
    require(text.count(pos)==1,'missing flush')
    text=text.replace(pos,pos+'\n        std::cout<<"calls "<<calls<<"\\n"; calls=0;')
    if not gpu:
        # CPU-only synthetic stress. Admit additional paths so that several
        # partial batches reach the same deep layer. Never discard a true hit.
        if 'moved-row' in patches:
            pos='r && bloom(t.f[r],key(*t.t,t.map,candidate),false)'
            require(text.count(pos)==1,'missing lazy filter')
            text=text.replace(pos,'r && (stress_move(r,m) || bloom(t.f[r],key(*t.t,t.map,candidate),false))')
        else:
            pos='if (r && r<=radius && !bloom'
            require(text.count(pos)==1,'missing filter')
            text=text.replace(pos,'if (r && r<=radius && !stress_move(r,m) && !bloom')
        helper='''HD bool stress_move(U r,U m) {
    if (!std::getenv("FTO_TEST_EXTRA")) return false;
    return m<(r>=3 ? 6u : 1u);
}
'''
        text=text.replace('HD void expand(',helper+'HD void expand(')
    src.write_text(text)
    cc=['nvcc','-arch=sm_86','-lineinfo'] if gpu else ['c++','-x','c++']
    exe=path/'engine'
    subprocess.run([*cc,'-std=c++17','-O3','-DFTO_L40S',str(src),'-o',str(exe)],check=True)
    for kind,patch in [('goal','direct-goal'),('center','center-polynomial'),('view','moved-row'),
                       ('packed','packed-edge')]:
        if gpu or patch not in patches:
            continue
        bench=path/kind
        subprocess.run(['c++','-std=c++17','-O3','-DFTO_L40S','-I',str(unit),
                        str(HERE/f'{kind}_bench.cpp'),'-o',str(bench)],check=True)
        subprocess.run([bench,tmp/'model'],check=True)
    return exe


def run(tmp,exe,bodies,depth,radius,batch,gpu):
    root=play(solved,bodies[0])
    (tmp/'body').write_bytes(bytes(x-24 for x in root[24:]))
    full=ways(-1,3)
    args=[exe,tmp/'model',tmp/'body',depth,radius,4,full,batch,int(gpu),1,0,tmp/'corners']
    result=[]
    calls=0
    start=monotonic()
    env=dict(os.environ)
    env.pop('FTO_TEST_EXTRA',None)
    if not gpu and radius==3: env['FTO_TEST_EXTRA']='1'
    with subprocess.Popen(list(map(str,args)),env=env,stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,text=True) as proc:
        for k,base in enumerate(bodies):
            root=play(solved,base)
            mask=sum(1<<m for m in stabilizer(''.join(format(x,'x') for x in base) or '-')[1]) if gpu else 1
            n=full*mask.bit_count()
            header=[depth,n,mask,*[x-24 for x in root[24:]]]
            print('orbit',*header,file=proc.stdin,flush=True)
            require(proc.stdout.readline().split()==['ready',*map(str,header)],'worker setup')
            if not k:
                ready=monotonic()
            for i in ([0,180,181,182,183,184,185,186,187,188,189,190] if gpu else [0,1,13,14,180,419,1001,0]):
                print(i,file=proc.stdin,flush=True)
                lines=[]
                for line in proc.stdout:
                    if line.startswith('calls '):
                        calls+=int(line.split()[1])
                    else:
                        lines.append(line)
                    if line.startswith('done '): break
                require(lines[0].startswith(f'begin {i} ') and lines[-1].startswith(f'done {i} '),
                        'truncated shard')
                result.append(lines)
        proc.stdin.close()
        require(not proc.stdout.read() and proc.wait()==0,'worker failure')
    print(exe.parent.name,'batch',batch,'setup',round(ready-start,3),'steady',
          round(monotonic()-ready,3),'forward dispatches',calls,'shards',len(result),flush=True)
    return result,calls


def main(gpu,variant):
    with TemporaryDirectory() as d:
        tmp=Path(d)
        (tmp/'model').write_bytes(tables())
        (tmp/'corners').write_bytes(b''.join(x[:24] for x in [*moves,*frames]))
        engines=[build(tmp,name,gpu) for name in ('baseline',variant)]
        if gpu:
            with gzip.open(HERE/'results/pilot24/catalogue.gz','rt') as f:
                base=parse(f.read().splitlines()[1175-31].split()[2])
            cases=[([base],23,11,32768)]
        else:
            # Exercise a short goal, a prefix goal, a deeper goal,
            # no-hit paths, repeated shards, body switches and uneven batches.
            bodies=[[],undo([0,0,1,0]),undo([0,0,1,0,2,3,4])]
            cases=[(bodies,7,2,b) for b in (1,7,128)]+[(bodies,7,0,7),(bodies,8,3,7)]
        for test in cases:
            (a,na),(b,nb)=[run(tmp,exe,*test,gpu) for exe in engines]
            if not gpu and test[2]==3 and variant in ('sparse','both','all'):
                require(nb<na,'stress case did not exercise sparse batching')
            require(a==b,'mismatch in boundary, witness, multiplicity or node count')
            require(any(line.startswith('merged ') for block in a for line in block),'no hits')
            if not gpu:
                require(any(line.startswith('merged ') and len(line.split()[2])==7
                            for block in a for line in block),'no deep hit')
        print('Matched every shard, merged word, multiplicity and level count.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--a40',action='store_true')
    ap.add_argument('--variant',choices=('sparse','goal','both','center','view','packed','all'),default='sparse')
    args=ap.parse_args()
    main(args.a40,args.variant)
