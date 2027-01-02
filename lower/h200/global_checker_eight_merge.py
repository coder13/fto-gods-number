"""Audit separate slice branches and freeze a disjoint combined complement."""
from global_checker_eight_union import get,put,folder,require,gzip,keys,sys,json,check
from pathlib import Path
def run():
    target=Path(sys.argv[1])
    target.mkdir(exist_ok=True)
    base=get(folder/'four/splice-left.txt.gz')
    left=set(base)
    report=[]
    for m in sys.argv[2:]:
        d=folder/('eight'+m)
        gross=get(d/('added.tsv.gz' if m=='0' else 'standalone.tsv.gz'))
        prior=base if m=='0' else get(folder/('eight'+json.loads((d/'summary.json').read_text())['prior'])/'left.txt.gz')
        added=get(d/'added.tsv.gz')
        require(gross<=base and prior-gross==get(d/'left.txt.gz') and added==prior&gross,'ledger')
        require(left&gross<=added,'missing prerequisite')
        with gzip.open(d/'added.tsv.gz','rt') as f:
            for line in f:
                raw,w=line.split()
                check(bytes.fromhex(raw),[int(a,16) for a in w])
        report.append((m,len(gross),len(left&gross),len(left-gross)))
        left-=gross
    print(report,[sum(x[24:]==k for x in left) for k in keys])
    put(target/'left.txt.gz',''.join(x.hex()+'\n' for x in sorted(left)))
    put(target/'counts.tsv.gz',''.join('%s\t%d\t%d\t%d\n'%r for r in report))
if __name__=='__main__':run()
