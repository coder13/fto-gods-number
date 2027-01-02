"""Capacity gate for one short left normalizer followed by any right suffix."""
import json
from pathlib import Path
from time import monotonic

D=Path(__file__).resolve().parent/'results'

def main():
    start=monotonic()
    source=json.loads((D/'global-checker-normalizer-source.json').read_text())
    h=source['minimum_price_histogram_through_17']
    norm=json.loads((D/'global-checker-normalizer-capacity.json').read_text())
    costs={int(k):n for k,n in norm['actions_by_min_cost'].items()}
    assert costs=={6:120,7:72,8:1068} and h[:8]==[0]*8
    proj=json.loads((D/'global-checker-right-atlas-projection-all.json').read_text())
    out=[]
    for row in proj['reports']:
        r=row['rows'];base=row['upper'];extra=0;by_cost={}
        for l,nact in sorted(costs.items()):
            subtotal=0
            for k in range(23-l-8+1):
                n=sum(h[:23-l-k+1])
                subtotal+=n*(r[k]['preserving_words_max']+r[k]['swapping_words_max'])
            by_cost[l]=nact*subtotal
            extra+=by_cost[l]
        upper=base+extra
        out.append(dict(slice=row['slice'],base=base,normalizer_extra_upper=extra,
                        extra_by_cost=by_cost,upper=upper,uniform_upper=row['uniform_upper']+extra,
                        population=row['population'],fraction=upper/row['population']))
    result=dict(reports=out,seconds=round(monotonic()-start,3),
        scope='One frozen frame-zero diagonal source, zero or one center-normalizing left '
              'action of cost <=8, arbitrary additive right suffix, then any paired symmetry. '
              'All nonidentity actions use worst input palettes and overcount overlap. '
              'No seam discount, no other source atlases or longer normalizers.')
    (D/'global-checker-mixed-atlas-capacity.json').write_text(json.dumps(result,indent=2)+'\n')
    best=max(out,key=lambda r:r['upper'])
    print(json.dumps(best,indent=2))
if __name__=='__main__':main()
