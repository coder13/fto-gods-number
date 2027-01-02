"""Copy review artifacts into a reproducible source and evidence archive."""
from pathlib import Path
import hashlib,zipfile
def include(p):
    if not p.is_file() or p.name=='known.jsonl' or 'rebuild' in p.parts:return False
    if p.parts[0] not in {'audit','certificates','family-here','global-here','upper-here','tail','replication','portfolio','panel'} and len(p.parts)>1:return False
    return p.suffix in {'.md','.cpp','.py','.sh','.lean','.json','.jsonl','.csv','.log','.gz','.txt'} or p.name=='pi-short.tsv'
files=sorted(p for p in Path('.').rglob('*') if include(p))
with zipfile.ZipFile('FTO-review.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    sha=[]
    for p in files:
        data=p.read_bytes()
        sha.append(hashlib.sha256(data).hexdigest()+'  '+str(p)+'\n')
        z.writestr('FTO-review/'+str(p),data)
    z.writestr('FTO-review/SHA256SUMS',''.join(sha))
print(len(files),'files')
