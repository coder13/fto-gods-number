"""Compare conservative 22-turn coverage totals. Run from any directory."""
from pathlib import Path
import sys

directory = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent/'results'
totals = {134217727: 158645329920000, 26138916: 70355755008000, 76929280: 51387291648000}

def rows(name):
    return [s.split() for s in (directory/name).read_text().splitlines()]

def read_gpu(name, d, multi, returns=False):
    data=rows(name)
    if name.startswith('beam'):
        assert data.pop(0)==['decoded','2187','patterns','369600','colours','11520','corners','identity','0']
    left={}
    depth={}
    complete=0
    for r in data:
        if r[0] in ('depth','best_depth'):
            z=int(r[1])
            assert 0 <= z <= d or z==17
            assert z not in depth
            depth[z]=int(r[3])
            if multi:
                assert 0 <= int(r[5]) <= depth[z]
                complete+=int(r[5])
        if r[0]=='mask':
            m,n,c,u=map(int,r[1::2])
            assert totals[m]==n==c+u and 0<=u<=n
            left[m]=u
    assert sum(depth.values())==170016000 and left.keys()==totals.keys()
    assert sum(int(r[-1]) for r in data if r[0] in ('depth','best_depth'))==left[134217727]
    if not returns:
        assert sum(depth[k] for k in range(11))==6858526
    if multi:
        assert data[0]==['slots','96','audited',str((d-11)*6)]
        assert ['complete',str(complete),'partial',str(170016000-complete-depth[17]),'absent',str(depth[17])] in data
    return depth,left

def cpu(d):
    data=rows('anchors%d.log'%d)
    return {m:int([r for r in data if r[0]==k][-1][-1]) for k,m in zip(('all','selected','extended'),totals)}

def check():
    reference={d:cpu(d) for d in (12,13)}
    def baseline(name):
        return [r for r in rows(name) if r[0] not in ('anchors','length-13')]
    assert baseline('anchors13.log')==baseline('anchors13-baseline.log')
    previous=None
    for d in range(12,17):
        fname='multi%d.log'%d
        if not (directory/fname).exists():
            assert d==16
            break
        hist,left=read_gpu(fname,d,True)
        if d<=15:
            first,one=read_gpu('single%d.log'%d,d,False)
            assert first==hist
            assert all(left[k]<=one[k] for k in totals)
        if d in reference:
            assert all(left[k]>=reference[d][k] for k in totals)
        if previous:
            old,before=previous
            assert all(hist[k]==old[k] for k in range(d))
            assert all(left[k]<=before[k] for k in totals)
        previous=(hist,left)
        print(d, 'covered',totals[134217727]-left[134217727],'unchecked on ten labels',left[76929280])

def check_returns():
    for mode,prefix in [(1,'near'),(2,'away')]:
        previous=None
        for d in range(12,17):
            name=f'ret-{mode}-{d}.log'
            if not (directory/name).is_file():
                assert d==16
                break
            hist, left=read_gpu(name,d,True,True)
            # Shortest-orbit counts are exact even when witnesses collide.
            # A prefix of length <=11 already covers the entire right orbit.
            if d<=13:
                data=rows(f'{prefix}-{d}.log')
                counts=[r for r in data if r[0]=='orbit_count']
                assert sum(hist[k] for k in range(12))==int(counts[0][2])
                assert hist[12]==int(counts[0][4])+int(counts[0][6])
                assert hist[17]==int(counts[-1][-1])
                for key,m in zip(('all','selected','extended'),totals):
                    cpu_left=int([r for r in data if r[0]==key][-1][-1])
                    assert left[m]>=cpu_left
            if previous:
                old,before=previous
                assert all(hist[k]==old[k] for k in range(d))
                assert all(left[k]<=before[k] for k in totals)
            # The larger search should see at least as many distinct orbits
            # through each depth. No containment of capped witness sets is assumed.
            smaller = f'multi{d}.log' if mode==1 else f'ret-1-{d}.log'
            if (directory/smaller).is_file():
                h0,_=read_gpu(smaller,d,True,mode==2)
                for n in range(d+1):
                    assert sum(hist[k] for k in range(n+1))>=sum(h0[k] for k in range(n+1))
            previous=(hist,left)
            print(prefix,d,'covered',totals[134217727]-left[134217727],
                  'unchecked on ten labels',left[76929280])

def check_repeat():
    previous = None
    for d in range(12, 17):
        name = f'repeat-{d}.log'
        if not (directory/name).is_file():
            break
        hist, left = read_gpu(name, d, True, True)
        if d <= 13:
            data = rows('repeat-cpu-13.log')
            counts = [r for r in data if r[0]=='orbit_count']
            assert sum(hist[k] for k in range(12)) == int(counts[0][2])
            assert hist[12] == int(counts[0][4]) + int(counts[0][6])
            assert hist[17] == int(counts[d-12][-1])
            for key, m in zip(('all','selected','extended'), totals):
                cpu_left = int([r for r in data if r[0] == key][d-12][-1])
                assert left[m] >= cpu_left
        once, _ = read_gpu(f'ret-2-{d}.log', d, True, True)
        # Repeated excursions include all of the earlier shortest prefixes.
        for n in range(d+1):
            assert sum(hist[k] for k in range(n+1)) >= sum(once[k] for k in range(n+1))
        if previous:
            old, before = previous
            assert all(hist[k] == old[k] for k in range(d))
            assert all(left[k] <= before[k] for k in totals)
        previous = hist, left
        print('repeat', d, 'covered', totals[134217727]-left[134217727],
              'unchecked on ten labels', left[76929280])


def check_beam():
    hist,left=read_gpu('beam147-16.log',16,True,True)
    base,_=read_gpu('repeat-16.log',16,True,True)
    assert sum(hist[i] for i in range(9))==688762
    for n in range(15):
        assert sum(hist[i] for i in range(n+1))>=sum(base[i] for i in range(n+1))
    report=rows('beam147-families.log')
    families=[r for r in report if r[0]=='labels']
    assert [int(r[1]) for r in families]==[1,11,15]
    for i,k in [(3,134217727),(7,76929280)]:
        assert sum(int(r[i]) for r in families)==totals[k]
        assert sum(int(r[i+2]) for r in families)==left[k]
    joined=rows('merged-transfer.log')
    assert joined[-1]==['union','left','10998']
    assert joined[-2][0]=='beam147-counts16-96.bin'
    assert all(int(r[2])+int(r[6])==159667200 for r in joined[-4:-1])
    print('beam147','unchecked on ten labels',left[76929280],'joint direct residual',joined[-1][-1])


def check_lifted(prefix, baseline, totals12=None):
    previous=None
    for d in range(12,17):
        name=f'{prefix}-{d}.log'
        if not (directory/name).is_file():
            break
        hist,left=read_gpu(name,d,True,True)
        ref=f'{baseline}-{d}.log'
        if not (directory/ref).is_file():
            assert prefix == 'orbit9' and d == 16
            ref='seven-16.log'
        base,_=read_gpu(ref,d,True,True)
        for n in range(d+1):
            assert sum(hist[k] for k in range(n+1))>=sum(base[k] for k in range(n+1))
        if previous:
            old,before=previous
            assert all(hist[k]==old[k] for k in range(d))
            assert all(left[k]<=before[k] for k in totals)
        previous=hist,left
        records=rows(f'{prefix}-{d}-families.log')
        families=[r for r in records if r[0]=='labels']
        assert [int(r[1]) for r in families]==[1,11,15]
        for i,k in [(3,134217727),(7,76929280)]:
            assert sum(int(r[i]) for r in families)==totals[k]
            assert sum(int(r[i+2]) for r in families)==left[k]
        print(prefix,d,'remaining on eleven labels',families[1][5],'complete keys',families[1][11])
    if totals12 is None:
        return
    comparison=rows(f'{prefix}-compare.log')
    ds=[r for r in comparison if r[0]=='depth']
    assert [int(r[1]) for r in ds]==list(range(1,13))
    assert all(r[3]==r[5] for r in ds)
    assert sum(int(r[3]) for r in ds)==totals12[1]
    assert sum(int(r[3]) for r in ds[:-1])==totals12[0]


if __name__=='__main__':
    check()
    if (directory/'ret-1-12.log').exists():
        check_returns()
        check_repeat()
        if (directory/'beam147-16.log').exists():
            check_beam()
    if (directory/'seven-12.log').exists():
        check_lifted('seven','repeat',(831036,1716798))
    if (directory/'eight-12.log').exists():
        check_lifted('eight','seven',(874802,1829963))
        assert rows('eight-open-translate.log')[-1] == 'native new 1234702 native only 0 GPU only 0'.split()
        assert rows('eight-audit-new13.log')[0][:4] == 'new 1234702 replayed 2646166'.split()

    if (directory/'orbit9-12.log').exists():
        assert rows('open-13.log') == rows('orbit7-13.log')
        orig, compact = rows('orbit7-check.log')
        assert orig[0] == compact[0] and orig[1] != compact[1]
        check_lifted('orbit9','eight')
    if (directory/'orbit10-12.log').exists():
        check_lifted('orbit10','orbit9')
