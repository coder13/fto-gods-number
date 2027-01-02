"""Join one-turn target neighborhoods to frozen verified scramble banks."""
import argparse,csv,gzip,hashlib,json,time
from pathlib import Path
from quotient_audit import EdgeCanonical,key
from extend23 import check,inverse,rename
from model import play

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('inventory',type=Path);p.add_argument('inverse',type=Path)
    p.add_argument('queue',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--depth',type=int,choices=(1,2),default=1)
    a=p.parse_args();start=time.perf_counter();c=EdgeCanonical()
    raw=gzip.decompress(a.queue.read_bytes())
    assert hashlib.sha256(raw).hexdigest()=='b5d1e6acd40160179ec1ff382c630c142fa6a691107f181721667fc2c1dfab93'
    bank={};counts={'original':0,'inverse':0}
    def add(x,w,source):
        if len(w)>23:return
        k,g,_=key(c,x)
        v=tuple(rename(c.can.group[g][0],w))
        old=bank.get(k)
        if old is None or (len(v),v,source)<(len(old[0]),old[0],old[1]):
            bank[k]=(v,source)
    manifest=json.loads((a.inventory/'manifest.json').read_text())
    for i in range(48):
        path=a.inventory/f'pair-{i:02}'/'verified.tsv.gz'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==manifest['files'][str(path.relative_to(a.inventory))]
        with gzip.open(path,'rt') as f:
            for j,r in enumerate(csv.DictReader(f,delimiter='\t')):
                w=tuple(int(t,16) for t in r['solution'])
                if len(w)<=23:
                    add(bytes.fromhex(r['position']),w,f'original:{i}:{j}');counts['original']+=1
    with gzip.open(a.inverse,'rt') as f:
        for r in f:
            x,w,*_=r.split()
            add(bytes.fromhex(x),tuple(int(t,16) for t in w),'inverse:'+x[:24])
            counts['inverse']+=1
    setup=time.perf_counter()-start
    def solve(x):
        best=None
        paths=[()]+[(m,) for m in range(16)]
        if a.depth==2:
            paths += [(m,n) for m in range(16) for n in range(16) if m%8!=n%8]
        for path in paths:
            y=play(x,path)
            k,g,_=key(c,y)
            if k not in bank:continue
            w,source=bank[k]
            v=path+tuple(rename(inverse(c.can.group[g][0]),w))
            if len(v)>23:continue
            if best is None or (len(v),v,source)<best:best=(len(v),v,source)
        return best
    controls=0
    for k in sorted(k for k,(w,_) in bank.items() if len(w)<=23-a.depth)[:3]:
        x=play(k,[8] if a.depth==1 else [8,9]);answer=solve(x)
        assert answer is not None
        check(x,answer[1]);controls+=1
    hits=[];queries=0
    for i,line in enumerate(raw.decode().splitlines()):
        x=bytes.fromhex(line.split()[-1]);best=solve(x);queries+=17+(224 if a.depth==2 else 0)
        if best:
            n,v,source=best;check(x,v)
            hits.append((i,x.hex(),''.join(f'{t:x}' for t in v),source))
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'hits.tsv').write_text(''.join('\t'.join(map(str,r))+'\n' for r in hits))
    report=dict(bank_rows=counts,bank_classes=len(bank),eligible_one_turn_bank_classes=sum(len(v[0])<=22 for v in bank.values()),
                depth=a.depth,targets=len(raw.splitlines()),queries=queries,verified_hits=len(hits),positive_controls=controls,setup_s=setup,
                total_s=time.perf_counter()-start,scope='Bounded entrance extensions of the frozen original and inverse witness banks; positive hits dual-replayed only.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
