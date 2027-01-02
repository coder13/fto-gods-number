"""Prepare a bounded multi-family A40 search for exec-pod."""
import base64
import gzip
import hashlib
import json
import lzma
import re
import tarfile

from trial_payload import HERE, STAGE, proposal

FAMILIES=(1177,1113,1246,1238,1224,1250,1146,1181,1183)


def batch(families=FAMILIES, seed_archive='batch-seeds.tar.gz', histogram=False):
    if not families or len(set(families))!=len(families) or min(families)<31:
        raise ValueError('invalid family list')
    argv=proposal('A40',0.59)
    _,files=json.loads(lzma.decompress(base64.b64decode(''.join(argv[6:]))))
    files['lower/h200/runpod_batch.sh']=(HERE/'runpod_batch.sh').read_text()
    if histogram:
        files['lower/h200/runpod_hist_batch.sh']=(HERE/'runpod_hist_batch.sh').read_text()
        files['lower/h200/distance_histogram.py']=(HERE/'distance_histogram.py').read_text()
        files['lower/h200/fleet_audit.py']=(HERE/'fleet_audit.py').read_text()
    for module in ('pilot_rows','audit_rows','fleet_audit','union_check'):
        files['lower/h200/'+module+'.py']=(HERE/(module+'.py')).read_text()
    with gzip.open(HERE/'results/pilot24/catalogue.gz','rt') as f:
        rows=f.read().splitlines()
    files['catalogue']=''.join((row if i in families else '1 1 -')+'\n'
                               for i,row in enumerate(rows[:max(families)-30],31))
    if len(rows)<max(families)-30:
        raise ValueError('short catalogue')
    files['families.txt']=' '.join(map(str,families))+'\n'
    pattern=re.compile(r'axis([0-9]+)\.(22|23)/(plan|[0-9]{7})\.json')
    with tarfile.open(HERE/'results/runpod-a40'/seed_archive) as archive:
        for item in archive:
            match=pattern.fullmatch(item.name)
            if not item.isfile() or not match or int(match[1]) not in families:
                raise ValueError('unexpected seed member')
            files['data/pilot/'+item.name]=archive.extractfile(item).read().decode()
    runner='runpod_hist_batch.sh' if histogram else 'runpod_batch.sh'
    packed=lzma.compress(json.dumps([['lower/h200/'+runner],files]).encode())
    data=base64.b64encode(packed).decode()
    result=['python3','-I','-B','-c',STAGE,hashlib.sha256(packed).hexdigest()]
    result.extend(data[i:i+4096] for i in range(0,len(data),4096))
    if len(result)>256 or max(map(len,result))>4096:
        raise ValueError('exec-pod argument limits exceeded')
    return result


if __name__=='__main__':
    args=batch()
    print('arguments',len(args),'bytes',sum(len(x)+1 for x in args))
