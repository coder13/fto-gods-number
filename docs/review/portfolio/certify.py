from robust import *
# Independent direct counting. No assumptions about uniformity within an orbit.
results=[]
for line in Path('robust-search.txt').read_text().splitlines():
    n,*sel=map(int,line.split())
    rec=verify(sel)
    assert rec['unnamed21']+rec['unnamed23']==n
    print(n,rec['percent'],rec['seeds'],rec['far'],rec['unique'],rec['both'])
    results.append(rec)
champion=min(results,key=lambda r:r['percent'])
print(champion)
Path('robust-certified.json').write_text(json.dumps(dict(best=champion,frozen_with_fallback=verify(select),all=results),indent=2)+'\n')
