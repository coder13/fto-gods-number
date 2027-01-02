"""Independently check inverse-inventory provenance and coverage of the input rows."""
import argparse, csv, gzip, hashlib, json
from pathlib import Path
from quotient_audit import EdgeCanonical, key
from replay_bench import fast
from extend23 import check, inverse, rename
from audit_rows import native_end
from model import rotations, solved, frames, step, play, undo

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('inventory',type=Path);p.add_argument('baseline',type=Path)
    p.add_argument('result',type=Path);p.add_argument('--prior',type=Path,action='append',default=[])
    a=p.parse_args();meta=json.loads((a.result/'report.json').read_text())
    c=EdgeCanonical();known=set()
    for f in [a.baseline,*a.prior]:
        with gzip.open(f,'rt') as z:
            for line in z:
                fields=line.split();known.add(key(c,bytes.fromhex(fields[1] if f==a.baseline else fields[0]))[0])
    files=[a.inventory/f'pair-{i:02}'/'verified.tsv.gz' for i in range(48)]
    manifest=json.loads((a.inventory/'manifest.json').read_text())
    for f in files:assert sha(f)==manifest['files'][str(f.relative_to(a.inventory))]
    for f in files:
        with gzip.open(f,'rt') as z:
            for row in csv.DictReader(z,delimiter='\t'):
                known.add(key(c,bytes.fromhex(row['position']))[0])
    rows={};targets=set();digest=hashlib.sha256()
    with gzip.open(a.result/'witnesses.tsv.gz','rb') as z:
        for line in z:
            digest.update(line);x,w,pair,row,h=line.decode().split()
            x=bytes.fromhex(x);w=tuple(int(m,16) for m in w)
            pos=(int(pair),int(row))
            assert pos not in rows and x not in targets and x not in known
            canonical,_,actual_h=key(c,x)
            assert canonical==x and actual_h==int(h)
            rows[pos]=(x,w,int(h));targets.add(x)
    assert digest.hexdigest()==meta['output_sha256'] and len(targets)==meta['fresh_classes']
    count=0;matched=0
    with fast(True):
        for pair,f in enumerate(files):
            with gzip.open(f,'rt') as z:
                for row_index,row in enumerate(csv.DictReader(z,delimiter='\t')):
                    x=bytes.fromhex(row['position']);w=tuple(int(m,16) for m in row['solution'])
                    goal=native_end(x,w);p0=inverse(rotations[frames.index(goal)])
                    forward=tuple(rename(p0,undo(w)))
                    assert play(solved,forward)==step(x,p0)
                    y=play(solved,undo(forward));k,g,h=key(c,y)
                    assert k in known or k in targets
                    if (pair,row_index) in rows:
                        a,v,hh=rows[(pair,row_index)]
                        assert (a,v,hh)==(k,tuple(rename(c.can.group[g][0],forward)),h)
                        check(a,v);matched+=1
                    count+=1
    assert matched==len(rows) and count==meta['source_rows']
    print(json.dumps(dict(source_rows=count,provenance_replayed=matched,
                          output_sha256=digest.hexdigest(),scope='All source inverses accounted for in supplied known or fresh sets.'),indent=2))
if __name__=='__main__':main()
