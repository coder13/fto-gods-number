"""Transfer full-family solutions over a single boundary turn and replay offers."""
import argparse
import gzip
from pathlib import Path
import subprocess
import sys
from short_receipts import ROOT
from model import solved, moves, frames, corner_tree, group_actions, play

HERE=Path(__file__).resolve().parent

def main(work, individual=False, two=False, wide=False, three=False, new_families=False):
    work.mkdir(parents=True,exist_ok=False)
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]
    corners=sorted(corner_tree())
    import re
    round_no=27 if new_families else 20 if three else (19 if two else 18) if wide else 17 if two and individual else 16 if two else 15 if individual else 14
    files=[HERE/'wave_direct.tsv',HERE/'wave_gaps.tsv',HERE/'extend_gaps.tsv']
    files += [f for f in sorted(HERE.glob('*_hits.tsv'))
              if not (re.fullmatch(r'round(\d+)_hits.tsv',f.name)
                      and int(re.fullmatch(r'round(\d+)_hits.tsv',f.name)[1])>=round_no)]
    known=set()
    words={}
    for f in files:
        for l in f.open():
            r,i,w=l.split()
            key=int(r),int(i)
            known.add(key)
            if key not in words or len(w)<len(words[key]): words[key]=w
    gaps={(r,int(i)) for r,row in enumerate(rows) for i in row[3:]}-known
    (work/'model').write_bytes(solved+b''.join(moves+frames+corners)+b''.join(p+c for p,c in group_actions()))
    (work/'wanted.txt').write_text(''.join(row[0]+'\n' for row in rows))
    (work/'gaps.txt').write_text(''.join(f'{rows[r][0]} {r} {i}\n' for r,i in sorted(gaps)))
    bundle=HERE/'families/bundle'
    import json
    import hashlib
    source_hashes={int(r):sha for r,sha in (l.split() for l in (HERE/('transfer_sources_new.tsv' if new_families else 'transfer_sources.tsv')).open())}
    ids=sorted(source_hashes)
    files=[]
    for r in ids:
        path=work/f'family{r}.txt'
        raw=gzip.decompress((bundle/f'{r}.txt.gz').read_bytes())
        assert hashlib.sha256(raw).hexdigest()==source_hashes[r]
        path.write_bytes(raw)
        files.append(path)
    (work/'sources.txt').write_text(''.join(str(p)+'\n' for p in files))
    if individual:
        with (work/'individual.txt').open('w') as f:
            for (r,i),w in sorted(words.items()):
                print(rows[r][0],i,w,file=f)
    exe=work/'transfer' 
    subprocess.run(['c++','-std=c++17','-O3']+(['-DFTO_THREE'] if three else ['-DFTO_TWO'] if two else [])+(['-DFTO_WIDE'] if wide else [])+[str(HERE/'family_transfer.cpp'),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],cwd=work,check=True)
    sys.path.insert(0,str(ROOT/'lower/h200'))
    from extend23 import check
    found={}
    for l in (work/'transfers.tsv').open():
        r,i,w=l.split()
        r,i=int(r),int(i)
        assert (r,i) in gaps and (r,i) not in found
        word=tuple(int(m,16) for m in w) if w!='-' else ()
        x=corners[i]+bytes.fromhex(rows[r][0])
        assert len(word)<=23 and play(x,word) in frames
        check(x,word)
        found[r,i]=w
    out=HERE/f'round{round_no}_hits.tsv'
    if out.exists():
        assert out.read_text()==''.join(f'{r}\t{i}\t{w}\n' for (r,i),w in sorted(found.items()))
    if found:
        out.write_text(''.join(f'{r}\t{i}\t{w}\n' for (r,i),w in sorted(found.items())))
    remaining=gaps-found.keys()
    closed=[r for r in range(len(rows)) if any(a==r for a,b in gaps) and not any(a==r for a,b in remaining)]
    print('source families',len(ids),'unresolved before',len(gaps),'new verified',len(found),
          'touched',len({r for r,i in found}),'new closures',closed,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('work',type=Path)
    ap.add_argument('--individual',action='store_true')
    ap.add_argument('--two',action='store_true')
    ap.add_argument('--wide',action='store_true')
    ap.add_argument('--three',action='store_true')
    ap.add_argument('--new-families',action='store_true')
    a=ap.parse_args()
    main(a.work.resolve(),a.individual,a.two,a.wide,a.three,a.new_families)
