"""Count literal word reuse in complete FTO1 ledgers (no solving)."""
from collections import Counter
import argparse
import gzip
import hashlib
import json
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledgers',type=Path,nargs='+')
    a=p.parse_args()
    counts=Counter(); sources=[]
    for path in a.ledgers:
        raw=gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_bytes()
        lines=raw.decode().splitlines()
        tag,body=lines[0].split()
        assert tag=='FTO1' and len(bytes.fromhex(body))==36 and len(lines)==11521
        words=set(lines[1:])
        assert all(len(w)<=23 and all(c in '0123456789abcdef' for c in w) for w in words)
        counts.update(words)
        sources.append(dict(body=body,sha256=hashlib.sha256(raw).hexdigest(),distinct_words=len(words)))
    print(json.dumps(dict(sources=sources,distinct_words=len(counts),
                          word_body_multiplicity=dict(sorted(Counter(counts.values()).items())),
                          scope='Literal words only. Equivalent actions and symmetries are not canonicalized.'),indent=2))
if __name__=='__main__': main()
