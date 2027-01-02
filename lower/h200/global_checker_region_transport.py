"""Ingest arbitrary framed-coordinate positive witnesses into a frozen region."""
import argparse
from functools import lru_cache
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sqlite3
from time import perf_counter

from extend23 import check, rename
from global_checker_region_ingest import Region, NC
from global_checker_region_stream import digest_file
from global_checker_target_ownership import Canonical
from model import require, solved

UPSERT = """INSERT INTO hits VALUES(?,?,?,?,?,?)
ON CONFLICT(id) DO UPDATE SET n=excluded.n,w=excluded.w,
 source=excluded.source,line=excluded.line,g=excluded.g
WHERE (excluded.n,excluded.w,excluded.source,excluded.line,excluded.g)
    < (hits.n,hits.w,hits.source,hits.line,hits.g)"""


def records(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt') as f:
        for line, text in enumerate(f, 1):
            key, raw, word = text.rstrip('\n').split('\t')
            state = bytes.fromhex(raw)
            require(sha256(state).hexdigest() == key and len(state) == 60, 'state key')
            require(len(word) <= 23 and all(c in '0123456789abcdef' for c in word),
                    'solution syntax')
            yield line, state, word


def body_status(masks, bodies):
    width = NC//8
    lines = []
    complete = partial = empty = 0
    for b in range(bodies):
        row = masks[b*width:(b+1)*width]
        n = sum(x.bit_count() for x in row)
        if n == NC:
            complete += 1
            first = '-'
        else:
            partial += n > 0
            empty += n == 0
            byte = next(i for i,x in enumerate(row) if x != 255)
            first = str(byte*8 + next(j for j in range(8) if not row[byte] & (1<<j)))
        lines.append(f'{b}\t{n}\t{NC-n}\t{first}\n')
    return ''.join(lines).encode(), dict(complete=complete,partial=partial,empty=empty)


def ingest(region, paths, output):
    start = perf_counter()
    require(not output.exists(), 'fresh output required')
    output.mkdir(parents=True)
    can = Canonical()
    # A target edge can only be reached from an edge in its symmetry orbit.
    edges = {b[:12] for b in region.bodies}
    edge_images = {bytes(get(solved[:24] + e + solved[36:])).translate(c)
                   for e in edges for get,c in can.edge}
    db = sqlite3.connect(output/'union.sqlite')
    db.execute('CREATE TABLE hits(id INTEGER PRIMARY KEY,n INTEGER,w TEXT,'
               'source TEXT,line INTEGER,g INTEGER)')
    @lru_cache(maxsize=65536)
    def verify(state, word):
        return check(state, tuple(int(c,16) for c in word))
    events = []
    try:
        for path in paths:
            digest = digest_file(path)
            before = db.execute('SELECT count(*) FROM hits').fetchone()[0]
            n = outside = edge_skipped = 0
            batch = []
            for line, state, word in records(path):
                n += 1
                if state[24:36] not in edge_images:
                    outside += 1
                    edge_skipped += 1
                    continue
                verify(state, word)
                if state[24:] in region.body_ids and state[:24] in region.corner_ids:
                    g = 0
                    require(can.apply(state,g) == state, 'identity transport')
                    target, w = state, word
                else:
                    target, g = can.key(state)
                    if target[24:] not in region.body_ids or target[:24] not in region.corner_ids:
                        outside += 1
                        continue
                    w = ''.join(format(m,'x') for m in rename(can.group[g][0],
                                                              [int(c,16) for c in word]))
                    verify(target, w)
                b,c = region.locate(target)
                batch.append((b*NC+c,len(w),w,digest,line,g))
                if len(batch) == 4096:
                    db.executemany(UPSERT,batch); batch.clear(); db.commit()
            if batch:
                db.executemany(UPSERT,batch); db.commit()
            require(digest_file(path)==digest, 'source changed during ingestion')
            after = db.execute('SELECT count(*) FROM hits').fetchone()[0]
            events.append(dict(source_sha256=digest, rows=n, outside=outside, edge_skipped=edge_skipped,
                               new=after-before, duplicates=n-outside-(after-before)))
        masks = bytearray(len(region.bodies)*(NC//8))
        count = 0
        h = sha256()
        with gzip.open(output/'provenance.tsv.gz','wt') as f:
            for id,n,w,source,line,g in db.execute('SELECT * FROM hits ORDER BY id'):
                b,c = divmod(id,NC)
                require(0<=b<len(region.bodies) and n==len(w), 'stored index')
                masks[b*(NC//8)+c//8] |= 1<<(c%8)
                row = f'{b}\t{c}\t{w}\t{source}\t{line}\t{g}\n'
                f.write(row); h.update(row.encode()); count += 1
        (output/'proven.bin.gz').write_bytes(gzip.compress(masks,mtime=0))
        status, body_counts = body_status(masks,len(region.bodies))
        (output/'body-status.tsv.gz').write_bytes(gzip.compress(status,mtime=0))
        report = dict(region_manifest_sha256=region.manifest_sha, proven=count,
                      body_counts=body_counts, body_status_sha256=sha256(status).hexdigest(),
                      unknown=len(region.bodies)*NC-count, events=events,
                      provenance_sha256=h.hexdigest(), mask_sha256=sha256(masks).hexdigest(),
                      seconds=perf_counter()-start,
                      scope='Positive replay only; unknown targets are not excluded.')
        (output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        return report
    finally:
        db.close()


def audit(region, output, paths):
    sources = {digest_file(p):p for p in paths}
    can = Canonical()
    report = json.loads((output/'report.json').read_text())
    require(report['region_manifest_sha256']==region.manifest_sha,'region manifest')
    needed = {}
    raw = gzip.decompress((output/'provenance.tsv.gz').read_bytes())
    require(sha256(raw).hexdigest()==report['provenance_sha256'],'provenance hash')
    for row in raw.decode().splitlines():
        b,c,w,d,line,g = row.split('\t')
        b,c,line,g = map(int,(b,c,line,g))
        require(0<=b<len(region.bodies) and 0<=c<NC and 0<=g<576 and d in sources,
                'provenance range')
        require((d,line) not in needed,'source row used twice')
        needed[d,line] = (b,c,w,g)
    masks = bytearray(len(region.bodies)*(NC//8))
    count=0
    for d in sorted({d for d,_ in needed}):
        for line,state,word in records(sources[d]):
            entry=needed.pop((d,line),None)
            if entry is None: continue
            b,c,w,g=entry
            check(state,tuple(int(x,16) for x in word))
            target=can.apply(state,g)
            mapped=''.join(format(m,'x') for m in rename(can.group[g][0],
                                                        [int(x,16) for x in word]))
            require(target==region.corners[c]+region.bodies[b] and mapped==w,
                    'transport provenance')
            check(target,tuple(int(x,16) for x in w))
            bit=b*(NC//8)+c//8
            require(not masks[bit] & (1<<(c%8)), 'duplicate target')
            masks[bit] |= 1<<(c%8); count+=1
    require(not needed and count==report['proven'],'missing provenance')
    require(bytes(masks)==gzip.decompress((output/'proven.bin.gz').read_bytes())
            and sha256(masks).hexdigest()==report['mask_sha256'],'mask')
    status, counts = body_status(masks,len(region.bodies))
    require(status==gzip.decompress((output/'body-status.tsv.gz').read_bytes()) and
            sha256(status).hexdigest()==report['body_status_sha256'] and
            counts==report['body_counts'], 'body status')
    return dict(verified=count, mask_sha256=report['mask_sha256'], body_counts=counts)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('output',type=Path)
    p.add_argument('sources',type=Path,nargs='+')
    p.add_argument('--audit',action='store_true')
    a=p.parse_args();r=Region(a.region)
    print(json.dumps(audit(r,a.output,a.sources) if a.audit else ingest(r,a.sources,a.output),
                     indent=2))


if __name__=='__main__': main()
