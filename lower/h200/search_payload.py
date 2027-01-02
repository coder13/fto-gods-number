"""Prepare the single-family A40 search as an exec-pod argv, offline."""
import base64
import gzip
import hashlib
import io
import json
import lzma
import re
import tarfile

from trial_payload import HERE, STAGE, proposal


def search():
    argv = proposal('A40', 0.59)
    packed = base64.b64decode(''.join(argv[6:]))
    _, files = json.loads(lzma.decompress(packed))
    files['lower/h200/runpod_search.sh'] = (HERE/'runpod_search.sh').read_text()
    for module in ('pilot_rows', 'audit_rows', 'fleet_audit', 'union_check'):
        files['lower/h200/'+module+'.py'] = (HERE/(module+'.py')).read_text()
    with gzip.open(HERE/'results/pilot24/catalogue.gz', 'rt') as f:
        row = f.read().splitlines()[1245-31]
    rows = files['catalogue'].splitlines()
    rows.extend(['1 1 -'] * max(0, 1245-30-len(rows)))
    rows[1245-31] = row
    files['catalogue'] = '\n'.join(rows)+'\n'
    with tarfile.open(HERE/'results/runpod-a40/seed1245.tar.gz') as archive:
        for item in archive.getmembers():
            if item.isdir():
                continue
            name = item.name
            if (not item.isfile() or not name.startswith(('axis1245.22/', 'axis1245.23/'))
                    or not re.fullmatch(r'axis1245\.(22|23)/(plan|[0-9]{7})\.json', name)):
                raise ValueError('unexpected seed member')
            files['data/pilot/'+name] = archive.extractfile(item).read().decode()
    packed = lzma.compress(json.dumps([['lower/h200/runpod_search.sh'], files]).encode())
    data = base64.b64encode(packed).decode()
    result = ['python3', '-I', '-B', '-c', STAGE, hashlib.sha256(packed).hexdigest()]
    result.extend(data[i:i+4096] for i in range(0, len(data), 4096))
    if len(result) > 256 or max(map(len, result)) > 4096:
        raise ValueError('exec-pod argument limits exceeded')
    return result


if __name__ == '__main__':
    args = search()
    print('arguments', len(args), 'bytes', sum(len(x)+1 for x in args))
