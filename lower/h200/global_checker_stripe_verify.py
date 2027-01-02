"""Check arithmetic and bitmap receipts emitted by the stripe audit."""
import argparse,gzip,hashlib,json
from pathlib import Path
from global_checker_stripe_capacity import joint_lower
from model import require

def run(d):
    r=json.loads((d/'report.json').read_text());g=11520
    u=r['stripe']['packed_union']
    require(u['side0_positions']==g*u['side0_slices'] and
            u['side1_positions']==g*u['side1_slices'] and
            u['union']==u['side0_positions']+u['side1_positions']-u['intersection'] and
            u['with_producer']==u['union']+u['producer_fresh'], 'packed union arithmetic')
    require(u['expanded_control'] and u['positive_control'],'expanded controls')
    require(u['with_frozen_inventory_exact']==
            (u['with_producer'] if u['full82_direct_edge_allowance']==0 else None),
            'frozen inventory scope')
    def lines(name):
        with gzip.open(d/name,'rt') as f:
            next(f)
            for line in f:yield line.split()
    n=0
    for edge,a,b,u,w,m,ca,cb,extra,holes in lines('failed-stripes.tsv.gz'):
        u,w,m,ca,cb,extra,holes=map(int,(u,w,m,ca,cb,extra,holes))
        require(g%u==0 and 0<m<=u and holes>0 and
                holes==max(0,m*g*w-ca-cb-extra),'stripe arithmetic')
        require(cb%(m*g//u)==0,'stripe incidence multiple')
        n+=1
    require(n==r['stripe']['failed_cuts'],'stripe count')
    k=0
    for edge,a,b,m,na,nb,ca,cb,low,extra,holes in lines('failed-spectral.tsv.gz'):
        m,na,nb,ca,cb,low,extra,holes=map(int,(m,na,nb,ca,cb,low,extra,holes))
        require(low==joint_lower(g,m,na,nb) and holes>0 and
                holes==max(0,low-ca-cb-extra),'spectral arithmetic')
        k+=1
    require(k==r['stripe']['spectral_failed_sectors'],'spectral count')
    for x in r['stripe']['dense']:
        masks=[gzip.decompress((d/(x['name']+f'-{side}.bin.gz')).read_bytes())
               for side in ('side0','side1','producer0','producer1')]
        require(all(len(m)==x['bytes'] for m in masks),'dense dimensions')
        require([hashlib.sha256(m).hexdigest() for m in masks[:2]]==x['mask_sha256'],'dense hashes')
        a,b,c,e=(int.from_bytes(m,'little') for m in masks)
        require((a.bit_count(),b.bit_count(),(a&b).bit_count(),(a|b).bit_count())==
                (x['side0'],x['side1'],x['overlap'],x['union']),'packed counts')
        require([c.bit_count(),e.bit_count()]==x['producer'] and
                (c&e).bit_count()==x['producer_overlap'] and
                ((c|e)&~(a|b)).bit_count()==x['producer_fresh_vs_packed'],'producer counts')
    return dict(stripe_cuts=n,spectral_cuts=k,dense_masks=4*len(r['stripe']['dense']))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path)
    print(json.dumps(run(p.parse_args().directory),indent=2))
