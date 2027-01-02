"""Dual-replay grouped scanner output and measure scoped canonical novelty."""
import argparse,csv,gzip,hashlib,json,time
from itertools import islice
from contextlib import nullcontext
from pathlib import Path
import benchmark as B
from quotient_audit import EdgeCanonical,key

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=Path);p.add_argument('inventory',type=Path)
    p.add_argument('report',type=Path)
    p.add_argument('--native-quotient',action='store_true',
                   help='Batch canonical keys with the optional native implementation')
    a=p.parse_args();start=time.perf_counter();c=EdgeCanonical()
    from quotient_native import NativeCanonical
    ctx=NativeCanonical(c.can.group) if a.native_quotient else nullcontext(None)
    with ctx as native:
        report=compare(a,c,native,start)
    a.report.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

def compare(a,c,native,start):
    known=set()
    def keys(xs):
        if native:
            it=iter(xs)
            while batch:=list(islice(it,50000)):
                yield from (k for k,_,_ in native.keys(batch))
        else:
            yield from (key(c,x)[0] for x in xs)
    for f in sorted(a.inventory.glob('pair-*/verified.tsv.gz')):
        with gzip.open(f,'rt') as z:
            known.update(keys(bytes.fromhex(row['position']) for row in
                              csv.DictReader(z,delimiter='\t')))
    setup=time.perf_counter()-start;raw=set();pairs={}
    for d in sorted(a.run.glob('pair-*')):
        pair=int(d.name.split('-')[1])
        hits=[d/f'group-{i}.hits' for i in range(2)]
        positions,metrics=B.verify_pair(pair,d,hits,set())
        raw.update(positions);pairs[pair]=len(positions)
    classes=set(keys(sorted(raw)))
    report=dict(pairs=len(pairs),raw_positions=len(raw),canonical_classes=len(classes),
        prior_classes=len(known),overlap_prior=len(classes&known),fresh_vs_v1=len(classes-known),
        setup_s=setup,total_s=time.perf_counter()-start,
        canonical_sha256=hashlib.sha256(b''.join(sorted(classes))).hexdigest(),
        scope='Dual-model replay of grouped hits; novelty only against frozen repeated-edge-v1, not all history or global census.')
    return report
if __name__=='__main__':main()
