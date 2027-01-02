"""Export and independently replay the pooled union in global coordinates."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

from global_checker_pooled_schedule import ROOT,PILOT,digest
from global_checker_target_schedule import load_edges
from global_checker_target_shards import body_at
from model import corner_tree,frames,group_actions,play,require
from extend23 import rename

def generate(report, output):
    sys.path.insert(0,str(PILOT))
    from wave_neighbor_cover import bundles
    r=json.loads(report.read_text())
    records={b['source']:b for b in r['bodies']}
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    renames=[tuple(rename(p,range(16))) for p,_ in group_actions()]
    corners=sorted(corner_tree()); ids={c:i for i,c in enumerate(corners)}
    from global_checker_body_union import body_keys,corner_key
    h=sha256(); count=0
    with output.open('xb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as out:
            for folder in bundles(r['stage']):
                manifest=json.loads((folder/'manifest.json').read_text())
                for label,rec in manifest.items():
                    n=int(label); row=records.pop(n)
                    body=bytes.fromhex(rec['body'])
                    low,ties=body_keys(body,actions)
                    require(low.hex()==row['body'],'body binding')
                    data=gzip.decompress((folder/f'{label}.txt.gz').read_bytes())
                    require(digest(data)==row['ledger_sha256'],'ledger binding')
                    lines=data.decode().splitlines()
                    require(lines[0]=='FTO1 '+body.hex() and len(lines)==11521,'ledger')
                    choices={}; binding=sha256()
                    for i,(corner,line) in enumerate(zip(corners,lines[1:])):
                        word=tuple(int(c,16) for c in line) if line!='-' else ()
                        ck,_,g=corner_key(corner,ties,actions)
                        ci=ids[ck]; v=tuple(renames[g][m] for m in word)
                        binding.update(f'{i}:{ci}:{g}:'.encode()+bytes(v)+b'\n')
                        candidate=(len(v),v,i,g)
                        if ci not in choices or candidate<choices[ci]:
                            choices[ci]=candidate
                    require(binding.hexdigest()==row['bindings_sha256'] and
                            len(choices)==row['targets'],'schedule binding')
                    for ci,(_,word,i,g) in sorted(choices.items()):
                        w=''.join(format(m,'x') for m in word) or '-'
                        line=f"{row['edge_index']}\t{row['centre_pair']}\t{ci}\t{w}\t{n}\t{i}\t{g}\n".encode()
                        out.write(line);h.update(line);count+=1
    require(not records and count==r['free_targets']+r['nonfree_targets'],'export total')
    return dict(targets=count,uncompressed_sha256=h.hexdigest(),
                gzip_sha256=digest(output.read_bytes()))

def audit(report,edge_path,export):
    r=json.loads(report.read_text())
    bodies={(b['edge_index'],b['centre_pair']):b for b in r['bodies']}
    require(len(bodies)==len(r['bodies']),'duplicate body address')
    edges=load_edges(edge_path); corners=sorted(corner_tree())
    from global_checker_body_union import body_keys,corner_key
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    last={}; counts={}; decoded={}; masses={}; h=sha256(); total=0
    with gzip.open(export,'rb') as f:
        for line in f:
            h.update(line)
            e,p,c,w,n,i,g=line.decode().rstrip('\n').split('\t')
            e,p,c,n,i,g=map(int,(e,p,c,n,i,g))
            row=bodies[e,p]
            require(row['source']==n and 0<=i<11520 and 0<=g<576 and
                    0<=c<11520 and 0<=e<len(edges),'address')
            require(c>last.get((e,p),-1),'duplicate or unsorted corner')
            last[e,p]=c
            word=tuple(int(x,16) for x in w) if w!='-' else ()
            require(len(word)<=23 and all(m<16 for m in word),'scramble')
            if (e,p) not in decoded:
                body=body_at(edges[e][0],p)
                low,ties=body_keys(body,actions)
                require(low==body,'canonical body')
                decoded[e,p]=(body,ties)
            body,ties=decoded[e,p]
            ck,mass,_=corner_key(corners[c],ties,actions)
            require(ck==corners[c],'canonical corner')
            masses[e,p]=masses.get((e,p),0)+mass
            require(body.hex()==row['body'] and play(corners[c]+body,word) in frames,
                    'independent target replay')
            counts[e,p]=counts.get((e,p),0)+1;total+=1
    require(set(counts)==set(bodies) and
            all(counts[k]==b['targets'] and masses[k]==b['raw_framed_mass']
                for k,b in bodies.items()),'body coverage')
    require(total==r['free_targets']+r['nonfree_targets'],'total')
    return dict(targets=total,uncompressed_sha256=h.hexdigest(),
                gzip_sha256=digest(export.read_bytes()))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('report',type=Path);p.add_argument('export',type=Path)
    p.add_argument('--audit-edges',type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.report,a.audit_edges,a.export) if a.audit_edges else
                     generate(a.report,a.export),indent=2))
