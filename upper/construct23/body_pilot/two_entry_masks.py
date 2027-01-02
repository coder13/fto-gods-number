"""Archive compact oriented masks and bind completed bodies to Lean manifests."""
import gzip,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    reports=json.loads((HERE/'two-entry-union.json').read_text())['reports']
    finish={r['candidate']:r for r in json.loads((HERE/'two-entry-finish/result.json').read_text())['reports']}
    out=HERE/'two-entry-masks';out.mkdir(exist_ok=True)
    manifest=[]
    for i,r in enumerate(reports):
        missing=set(r['missing_indices'])
        assert len(missing)==r['union_missing']
        if i in finish:
            added={int(l.split()[0]) for l in (HERE/f'two-entry-finish/{i}.tsv').read_text().splitlines()}
            assert added<=missing
            missing-=added
            assert len(missing)==finish[i]['remaining']
        mask=bytearray(1440)
        for j in missing:
            assert 0<=j<11520
            mask[j//8]|=1<<(j%8)
        (out/f'{i}.missing.bin').write_bytes(mask)
        folder=HERE/('two-entry-seven' if r['union_missing']==0 else 'two-entry-finished')/str(i)
        entry=dict(candidate=i,body=r['body'],missing=len(missing),mask_sha256=sha(mask))
        if not missing:
            assert (folder/'lean-timing.json').exists()
            hashes=json.loads((folder/'lean/manifest.json').read_text())
            for n,h in hashes.items():
                src=gzip.decompress((folder/'lean'/(n+'.lean.gz')).read_bytes())
                assert sha(src)==h and b'sorry' not in src
            stem=next(n for n in hashes if not n.endswith('Base') and 'Part' not in n)
            src=gzip.decompress((folder/'lean'/(stem+'.lean.gz')).read_bytes())
            assert b'theorem orbitCovered' in src
            entry.update(lean_stem=stem,lean_manifest_sha256=sha((folder/'lean/manifest.json').read_bytes()),
                ledger_sha256=sha(gzip.decompress((folder/'ledger.txt.gz').read_bytes())),
                words_sha256=sha((folder/'words.tsv').read_bytes()))
        manifest.append(entry)
    result=dict(format='11520 bits, little bit order, 1 means unresolved; index in sorted model.corner_tree()',
        union_sha256=sha((HERE/'two-entry-union.json').read_bytes()),
        finish_sha256=sha((HERE/'two-entry-finish/result.json').read_bytes()),candidates=manifest)
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print('candidates',len(manifest),'complete',sum(r['missing']==0 for r in manifest))
if __name__=='__main__':main()
