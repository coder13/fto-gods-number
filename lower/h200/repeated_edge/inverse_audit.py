"""Invert verified solution scrambles, normalizing solved frames first."""
import argparse, csv, gzip, hashlib, json, tarfile, time
from pathlib import Path
from quotient_audit import EdgeCanonical, key
import producer as R
from extend23 import check, inverse, rename
from model import rotations, solved, frames, step, play, undo

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path);p.add_argument('quotient',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter();c=EdgeCanonical()
    with gzip.open(a.quotient/'witnesses.tsv.gz','rt') as f:
        original={bytes.fromhex(l.split()[0]) for l in f}
    added={};all_keys=set();sources=0
    with tarfile.open(a.archive) as tar:
        for pair in (0,1,38):
            with gzip.GzipFile(fileobj=tar.extractfile(f'serial/pair-{pair:02}/verified.tsv.gz')) as f:
                for row in csv.DictReader((l.decode() for l in f),delimiter='\t'):
                    x=bytes.fromhex(row['position']);w=tuple(int(v,16) for v in row['solution'])
                    goal=check(x,w)
                    p0=inverse(rotations[frames.index(goal)])
                    forward=tuple(rename(p0,undo(w)))
                    assert play(solved,forward)==step(x,p0)
                    y=play(solved,undo(forward))
                    assert play(y,forward)==solved
                    k,g,h=key(c,y)
                    word=tuple(rename(c.can.group[g][0],forward))
                    assert play(k,word) in frames
                    all_keys.add(k);sources+=1
                    if k in original:continue
                    candidate=(len(word),word,x)
                    if k not in added or candidate<added[k]:added[k]=candidate
    with gzip.GzipFile(filename=str(a.output/'witnesses.tsv.gz'),mode='wb',mtime=0) as f:
        for x,(n,w,source) in sorted(added.items()):
            check(x,w)
            f.write((x.hex()+'\t'+''.join(f'{m:x}' for m in w)+'\t'+source.hex()+'\n').encode())
    report=dict(sources=sources,inverse_classes=len(all_keys),overlap_original=len(all_keys&original),
                new_classes=len(added),seconds=time.perf_counter()-start,
                scope='One inverse per supplied witness, normalized to solved frame; overlap with original repeated-edge classes only. Other historical ledgers not checked.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
