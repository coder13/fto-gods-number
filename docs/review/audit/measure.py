from pathlib import Path
import json,hashlib,re,statistics,sys,gzip
from collections import Counter
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'panel'))
from panel import *
from extend23 import check
from audit_rows import corners
from model import group_actions
P=Path(os.environ.get('PI_PROJECT',str(Path(__file__).resolve().parents[3]/'data/pi')))
s=json.loads((base/'panel/summary.json').read_text()); print('six-run panel',s['totals'])
for k in ('le21','le22','le23'):
    v=[r[k] for r in s['rows']]
    print(k,sum(v),100*sum(v)/552960,min(v),statistics.median(v),max(v),s['rows'][v.index(min(v))]['body'],s['rows'][v.index(max(v))]['body'])
for log in ('panel/join.log','tail/join.log','family-here/timings.log','family-here/check.log','family-here/timings-extended.log'):
    matches=re.findall(r'(\d+) trit tuples, (\d+) products, (\d+) pair tests, (\d+) hits, ([.0-9]+)s',(base/log).read_text())
    print(log, [sum(map(float,v)) for v in zip(*matches)])
cs=sorted(corners())
phy=set()
for name,x,_,_,_ in panel():
    images={step(c,step(x,p))[24:] for p,c in group_actions()}
    assert not images&phy
    phy.update(images)
    if len(images)!=576:print('stabilizer',name,len(images))
print('distinct bodies with symmetry',len(phy))
targets=json.loads((P/'pi_panel_targets.json').read_text())
assert targets['manifest_sha256']==s['manifest']
data={v['id']:v for v in targets['targets']}
look={(str(v['slice'])+'/'+str(v['sample']),v['corner']):v['id'] for v in data.values()}
assert len(data)==len(look)==192
D=dict((n,x[24:]) for n,x,*_ in panel())
best={};six={}
for source in ['pi_panel_receipts','pi_panel21_receipts','pi_unknown23_receipts','short']:
    if source=='short':rr=json.loads((H/'center-fibers-audit/pi-window-shortening.json').read_text())['improved_witnesses']
    else:rr=[json.loads(l) for l in (P/(source+'.jsonl')).read_text().splitlines()]
    for row in rr:
        if row.get('word'):
            k=row['id'];x=bytes.fromhex(data[k]['state']);w=row['word']
            check(x,[int(c,16) for c in w],23);best[k]=min(len(w),best.get(k,24))
for l in gzip.open(base/'panel/witnesses.tsv.gz','rt'):
    n,i,w=l.split();i=int(i)
    if (n,i) in look:
        k=look[n,i];x=cs[i]+D[n]
        assert x.hex()==data[k]['state']
        check(x,[int(c,16) for c in w],23);six[k]=len(w)
print('Pi', sorted(Counter(best.values()).items()),'six',sorted(Counter(six.values()).items()))
for d in (21,22,23):
    a={k for k,x in best.items() if x<=d};b={k for k,x in six.items() if x<=d}
    print('depth,Pi,six,intersection,union,new',d,len(a),len(b),len(a&b),len(a|b),sorted(b-a))
print('Pi witnesses outside six-run paths',[(k,v) for k,v in best.items() if k not in six][:4])
print('panel workload proportion',sum(v['le23'] for i,v in enumerate(s['rows']) if i not in (13,47))/(46*11520))
joined=six.copy()
for sl in ('6','23','4','20'):
    folder='tail' if sl in ('6','23') else 'replication'
    for l in gzip.open(base/folder/f'final-{sl}.tsv.gz','rt'):
        i,x,w=l.split()
        n=sl+'/1'
        if (n,int(i)) in look and w!='-':
            k=look[n,int(i)]; assert x==data[k]['state']
            check(bytes.fromhex(x),[int(c,16) for c in w],23)
            joined[k]=min(len(w),joined.get(k,24))
for d in (21,22,23):
    a={k for k,x in best.items() if x<=d};b={k for k,x in joined.items() if x<=d}
    print('including repairs, depth Pi joined intersection union new',d,len(a),len(b),len(a&b),len(a|b),sorted(b-a))
