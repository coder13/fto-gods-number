"""Reprice the existing palette DP with the full twelve-frame source atlas.

The palette DP depends only on the fixed S[0] palette and the target
slice. The source histogram is the only input that changes. This gate
allows arbitrary additive right suffixes, not a left normalizer.
"""
import json
from pathlib import Path

D=Path(__file__).resolve().parent/'results'

def main():
    source=json.loads((D/'global-checker-all-frames-atlas-source.json').read_text())
    old=json.loads((D/'global-checker-right-atlas-projection-all.json').read_text())
    mixed=json.loads((D/'global-checker-mixed-atlas-capacity.json').read_text())
    h=source['minimum_price_histogram_through_17']
    assert source['minimum_diagonal_price']==8 and h[:8]==[0]*8
    prior=json.loads((D/'global-checker-six-frames.json').read_text())
    assert source['budgets']['23']['states']==prior['diagonal']['states']['23']
    frame0=json.loads((D/'global-checker-normalizer-source.json').read_text())
    h0=frame0['minimum_price_histogram_through_17']
    assert all(sum(h[:k+1])>=sum(h0[:k+1]) for k in range(18))
    reports=[]
    for report in old['reports']:
        rows=[]
        for r in report['rows']:
            k=r['suffix'];d=23-k
            n=sum(h[:d+1]) if d<=17 else source['budgets']['23']['states']
            rows.append(dict(suffix=k,source_upper=n,
                upper=n*(r['preserving_words']+r['swapping_words_max']),
                uniform_upper=n*(r['preserving_words_max']+r['swapping_words_max'])))
        extra=mixed['reports'][report['slice']]['normalizer_extra_upper']
        upper=sum(r['upper'] for r in rows)
        uniform=sum(r['uniform_upper'] for r in rows)
        reports.append(dict(slice=report['slice'],population=report['population'],
            upper=upper,uniform_upper=uniform,with_frame0_normalizers_upper=upper+extra,
            uniform_with_frame0_normalizers_upper=uniform+extra,rows=rows))
    result=dict(source_minimum=8,source23=source['budgets']['23']['states'],
        source17=sum(h),reports=reports,
        scope='All twelve recorded frame prefix atlases, fixed edge and side palette, '
              'arbitrary additive right suffix and paired symmetry. No seam discounts. '
              'Palette DP reused unchanged; side-swapping inputs maximized independently.')
    (D/'global-checker-all-frames-gate.json').write_text(json.dumps(result,indent=2)+'\n')
    for k in ('upper','uniform_upper','with_frame0_normalizers_upper',
              'uniform_with_frame0_normalizers_upper'):
        best=max(reports,key=lambda r:r[k]);u=best[k];p=best['population']
        print(k,'slice',best['slice'],'bound',u,'percent',100*u/p,
              'minimum atlases for half',-(-p//(2*u)))
if __name__=='__main__':main()
