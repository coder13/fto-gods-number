"""Necessary edge support even with arbitrary entry generators in the mixed template."""
import csv,json,hashlib,subprocess,sys,tempfile
from pathlib import Path
from array import array
from global_checker_exit_floor import verify_inputs

def main(root,all_edges=False):
    if not __debug__:raise RuntimeError('verification requires assertions')
    verify_inputs(root)
    inc=root.parent/'jan1-cover'
    assert hashlib.sha256((root/'edges.csv').read_bytes()).hexdigest()=='1e68c44012e9084a5c12a825cbfdfd71981b6c96e960f3d9a43d8e55345344d7'
    for file,digest in [('capacity.cpp','cda84d0926f482e1e2c91fde5c36fb96cedfc54686b134d17f03b0576a7ae38a'),
                        ('input2.txt','dbccb27fe18da294934cb40f07170062b4b75d5797c427e5dabbdd02b11ae9b3')]:
        assert hashlib.sha256((inc/file).read_bytes()).hexdigest()==digest
    base=json.loads(Path(__file__).with_name('global_checker_exit_floor.json').read_text())
    ids=base['ids']
    archive={}
    with (root/'edges.csv').open() as f:
        for line in f:
            if line.startswith('edge_id'):continue
            row=line.split(',',1)
            if int(row[0]) in ids:
                fields=list(map(int,row[1].split(',')[1:]))
                archive[int(row[0])]=[1573679923200000-fields[1]-fields[2],fields[7]+fields[8]]
    N=416888
    dirs=[x['weights'] for x in base['eligible'][:2]]+[[1]*len(ids)]
    data=[[{} for _ in range(3)] for _ in dirs]
    rows=[]
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'counter'
        subprocess.run(['c++','-O3','-std=c++17','-I',inc,Path(__file__).with_name('global_checker_exit_short.cpp'),'-o',exe],check=True)
        if all_edges:
            with (inc/'input2.txt').open('rb') as src:
                result=subprocess.check_output([exe,'all',root/'edges.csv'],stdin=src)
            lines=result.decode().splitlines()
            cases={int(a[1]):list(map(int,a[2:])) for a in map(str.split,lines) if a[0]=='case'}
            assert len(cases)==269
            assert sum(m*g for m,g,s in cases.values())==231127325745936384
            prev=json.loads(Path(__file__).with_suffix('.json').read_text())
            for item in prev['rows']:
                assert cases[item['edge']][1:]==[item['gap'],item['top']]
            index=lines.index('take 13 power -1')
            for j,key in enumerate(('pre_lane','entry','entry_orbits'),2):
                record=prev['checks'][0][key]
                value=record if j==4 else record['required']
                assert lines[index+j].split()[:2]==[key,str(value)]
            sys.stdout.buffer.write(result)
            return
        with (inc/'input2.txt').open('rb') as src, subprocess.Popen([exe,*map(str,ids)],stdin=src,stdout=-1) as proc:
            for k,i in enumerate(ids):
                direct,=array('Q',proc.stdout.read(8))
                block=array('Q',proc.stdout.read(24*N))
                assert len(block)==3*N
                top=sum(block[::3])
                assert top==sum(block[1::3])
                deficit,alltwo=archive[i];short=alltwo-top
                assert short==direct
                gap=max(0,deficit-short)
                rows.append(dict(edge=i,deficit=deficit,short=short,top=top,gap=gap))
                for j,v in enumerate(block):
                    if not v:continue
                    idx,col=divmod(j,3)
                    for d,w in zip(data,dirs):
                        t=d[col];t[idx]=t.get(idx,0)+w[k]*v
            assert proc.stdout.read()==b'' and proc.wait()==0
    out=[]
    for d,w in zip(data,dirs):
        demand=sum(v*r['gap'] for v,r in zip(w,rows))
        item=dict(weights=w,demand=demand)
        for label,m in zip(['pre_lane','entry'],d):
            total=0
            for n,v in enumerate(sorted(m.values(),reverse=True),1):
                total+=v
                if total>=demand:break
            assert total>=demand
            item[label]=dict(required=n,before=total-v,through=total)
        # Each entry orbit contributes at most the stabilizer order
        # per physical edge, and at most the path count in total.
        need=demand;amount=0
        for price,i in sorted(((v,i) for i,v in d[2].items()),reverse=True):
            cap=min(need,d[1][i])
            amount+=cap//price
            need-=cap//price*price
            if cap%price:
                # Relax the last orbit in this class at its full price.
                amount+=1;need-=price
            if need<=0:break
        assert need<=0
        item['entry_orbits']=amount
        out.append(item)
    print(json.dumps(dict(rows=rows,checks=out),indent=2))
if __name__=='__main__':main(Path(sys.argv[1]),sys.argv[2:]==['--all'])
