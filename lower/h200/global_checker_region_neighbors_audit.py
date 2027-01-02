"""Replay propagated witnesses and compare to a frozen explicit inventory."""
import argparse
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path

from extend23 import check, rename
from global_checker_region_ingest import Region
from global_checker_target_ownership import Canonical
from model import play, require, undo


def read_solutions(data):
    out={}
    for line in data.splitlines():
        key,raw,w=line.split('\t')
        s=bytes.fromhex(raw);word=tuple(int(c,16) for c in w)
        require(sha256(s).hexdigest()==key and key not in out,'solution key')
        check(s,word);out[key]=(s,word)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('seeds',type=Path)
    p.add_argument('neighbors',type=Path);p.add_argument('prior',type=Path)
    p.add_argument('snapshot',type=Path);p.add_argument('--output',type=Path)
    a=p.parse_args();region=Region(a.region);can=Canonical()
    seeds=read_solutions(a.seeds.read_text())
    prior_data=gzip.decompress(a.prior.read_bytes())
    snapshot=json.loads(a.snapshot.read_text())
    require(sha256(prior_data).hexdigest()==snapshot['indexed_sha256'],'prior digest')
    prior={can.key(bytes.fromhex(s))[0] for s in prior_data.decode().splitlines()}
    require(len(prior)==snapshot['indexed_full_states'],'prior cardinality')
    counts=Counter();all_keys=set();lengths=Counter()
    for label in ('inside','outside'):
        words=read_solutions(gzip.decompress((a.neighbors/f'{label}-solutions.tsv.gz').read_bytes()).decode())
        prov=gzip.decompress((a.neighbors/f'{label}-provenance.tsv.gz').read_bytes()).decode()
        rows=[line.split('\t') for line in prov.splitlines()]
        require(len(rows)==len(words) and {r[0] for r in rows}==set(words),'provenance support')
        for key,seed,path,g in rows:
            s,w=words[key];root,v=seeds[seed]
            u=tuple(int(c,16) for c in path);g=int(g)
            require(len(u)+len(v)<=23 and 0<=g<576,'budget and transporter')
            raw=play(root,u)
            require(can.apply(raw,g)==s and tuple(rename(can.group[g][0],tuple(undo(u))+v))==w,
                    'transport provenance')
            require(can.key(s)[0]==s and (s[24:] in region.body_ids)==(label=='inside'),
                    'canonical membership')
            require(s not in all_keys,'duplicate class')
            all_keys.add(s);lengths[len(w)]+=1
            counts[label]+=1
    stabilizers=Counter()
    for s in all_keys:
        h=sum(can.apply(s,g)==s for g in range(576))
        require(h>0 and 576%h==0,'full stabilizer')
        stabilizers[h]+=1
    raw_mass=sum(n*(576//h) for h,n in stabilizers.items())
    overlap=len(all_keys & prior)
    result=dict(verified_classes=len(all_keys),inside=counts['inside'],outside=counts['outside'],
                seed_classes=len(seeds),seed_overlap=len(all_keys & {s for s,_ in seeds.values()}),
                explicit_prior_classes=len(prior),explicit_prior_overlap=overlap,
                fresh_vs_explicit_prior=len(all_keys)-overlap,
                full_stabilizers=dict(sorted(stabilizers.items())),raw_coloured_states=raw_mass,
                witness_lengths=dict(sorted(lengths.items())),
                scope='Exact union of supplied seeds and paths. Other historical inventories and global coverage are not included.')
    text=json.dumps(result,indent=2)+'\n'
    if a.output:a.output.write_text(text)
    print(text,end='')


if __name__=='__main__':main()
