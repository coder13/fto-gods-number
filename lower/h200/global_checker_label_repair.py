"""Try alternate legal frame colourings, keeping each original target unchanged."""
from global_checker_nearest_repair import *
from model import group_actions,identity,step,frames,solved
import json
def run_labels(inp,dst,ms,ids,paired=False):
    labels=[c for p,c in group_actions() if p==identity]
    require(len(labels)==12 and {step(c,solved) for c in labels}==set(frames),'goal frames')
    require(all({step(c,f) for f in frames}==set(frames) for c in labels),'goal preservation')
    items=[]
    for line in inp.read_text().splitlines():
        h,x=line.split()
        x=bytes.fromhex(x)
        require(sha256(x).hexdigest()==h,'digest')
        items.append(x)
    require(len(set(items))==len(items),'unique')
    dst.mkdir(exist_ok=False)
    begin=perf_counter()
    with subprocess.Popen([root/'upper/target/release/target-cpu',root/'data/upper/local-tables','1',str(ms)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        require(p.stdout.readline().strip()=='ready','ready')
        started=perf_counter()
        found={}
        attempts=[]
        for i,x in enumerate(items):
            inputs=set()
            for j in (ids[::-1] if paired and i%2 else ids):
                t=perf_counter()
                y=step(labels[j],x)
                s,back=normalize(stickers(y))
                require(s not in inputs,'duplicate normalized query')
                inputs.add(s)
                print(s,file=p.stdin,flush=True)
                echo,w=p.stdout.readline().rstrip('\n').split('\t')
                require(s==echo,'solver echo')
                raw=''
                if w:
                    v=[move(back[m]) for m in w.split()]
                    check(y,v)
                    check(x,v)
                    raw=''.join(format(a,'x') for a in v)
                    if x not in found or len(raw)<len(found[x]):found[x]=raw
                attempts.append((sha256(x).hexdigest(),j,raw,perf_counter()-t))
                if w and not paired:break
        p.stdin.close()
        require(p.wait()==0,'exit')
    (dst/'hits.tsv').write_text(''.join(x.hex()+'\t'+found[x]+'\n' for x in sorted(found)))
    (dst/'left.tsv').write_text(''.join(sha256(x).hexdigest()+'\t'+x.hex()+'\n' for x in items if x not in found))
    report=dict(ms=ms,labels=ids,paired=paired,setup=started-begin,elapsed=perf_counter()-begin,attempts=attempts)
    (dst/'log.json').write_text(json.dumps(report,indent=1)+'\n')
    print(len(items),len(found),report['elapsed'],[(k,sum(j==k and bool(w) for _,j,w,_ in attempts)) for k in ids])
if __name__=='__main__':
    run_labels(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]),list(map(int,sys.argv[4].split(','))),'--paired' in sys.argv)
