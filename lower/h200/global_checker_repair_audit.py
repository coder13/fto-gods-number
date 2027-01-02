"""Check exact partition after each targeted CPU pass, including subset retries."""
from global_checker_panel_gaps import keys,require,folder
from extend23 import check
from pathlib import Path
from hashlib import sha256
from collections import Counter
import sys
def targets(path):
    result=set()
    for line in path.read_text().splitlines():
        digest,raw=line.split()
        s=bytes.fromhex(raw)
        require(s not in result and sha256(s).hexdigest()==digest and s[24:] in keys,'target')
        result.add(s)
    return result
def audit(dst,paths):
    remaining=targets(folder/'dense15/remaining217.tsv')
    known={}
    for prefix in paths:
        before=set(remaining)
        missed=targets(prefix.with_suffix('.left'))
        success=set()
        for line in prefix.with_suffix('.tsv').read_text().splitlines():
            raw,w=line.split()
            x=bytes.fromhex(raw)
            require(x in remaining and x not in missed,'overlap')
            check(x,[int(a,16) for a in w])
            known[x]=w
            remaining.remove(x)
            success.add(x)
        log=prefix.with_suffix('.log').read_text().splitlines()
        require(log[0].startswith('setup ') and log[-1].startswith('elapsed '),'timing')
        attempts={sha256(x).hexdigest():len(known.get(x,'')) for x in missed|success}
        require(missed<=before and len(attempts)==len(log)-2 and attempts=={l.split()[0]:int(l.split()[1]) for l in log[1:-1]},'attempts')
        print(prefix,len(success),len(missed),log[-1])
    dst.mkdir(exist_ok=False)
    (dst/'added.tsv').write_text(''.join(x.hex()+'\t'+known[x]+'\n' for x in sorted(known)))
    counts=[]
    for i,k in enumerate(keys,1):
        xs=sorted(x for x in remaining if x[24:]==k)
        counts.append(len(xs))
        if xs:(dst/f'body{i}.tsv').write_text(''.join(sha256(x).hexdigest()+'\t'+x.hex()+'\n' for x in xs))
    print('remaining',len(remaining),counts,'solutions',Counter(map(len,known.values())))
if __name__=='__main__':audit(Path(sys.argv[1]),list(map(Path,sys.argv[2:])))
