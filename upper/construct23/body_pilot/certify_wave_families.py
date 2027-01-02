"""Archive checked full-family certificates from a reconstructed trace."""
import argparse,gzip,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from family_proofs import checked,gap_rows,sha
ROWS=(189,199,203,251,370,380,441,443,450,469,549,551,579,605,608,627,630,632,644,650,658,659)
def main(work,out,selected=ROWS):
    out.mkdir(parents=True,exist_ok=True);rows=gap_rows()
    manifest={}
    assert len(set(selected))==len(selected)
    for r in selected:
        raw=(work/(rows[r][0]+'.txt')).read_bytes()
        text,info=checked(r,raw,work)
        assert info[2]==rows[r][0] and info[3]==11520 and info[4]<=23
        for name,data in ((f'{r}.txt.gz',raw),(f'Family{r}.lean.gz',text.encode())):
            dest=out/name;encoded=gzip.compress(data,mtime=0)
            if dest.exists():assert dest.read_bytes()==encoded
            else:dest.write_bytes(encoded)
        manifest[str(r)]=dict(body=rows[r][0],ledger_sha256=sha(raw),
            lean_sha256=sha(text.encode()),rows=info[3],max_length=info[4],at_23=info[5])
        (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
        print('verified',r,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('work',type=Path);p.add_argument('out',type=Path);p.add_argument('rows',type=int,nargs='*')
    a=p.parse_args();main(a.work.resolve(),a.out.resolve(),a.rows or ROWS)
