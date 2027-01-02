"""Palette-sensitive whole-slice veto for additive right extensions.

Counts local-trace-normal suffix words by possible target palette. The
opposite source palette is relaxed to the most favorable balanced palette.
Use --all for the bounded 24-slice audit; the default checks slice 12.
"""
import argparse,json,struct,subprocess,tempfile
from pathlib import Path
from time import monotonic
from global_checker_guard_slice_seeds import S,inv
from model import allow,group_actions,moves,solved

D=Path(__file__).resolve().parent/'results'
def pack(p):return sum(v<<(2*i) for i,v in enumerate(p))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--all',action='store_true')
    args=ap.parse_args()
    start=monotonic()
    source=json.loads((D/'global-checker-normalizer-source.json').read_text())
    meta=json.loads((D/'global-checker-shared-six-8x32.json').read_text())
    plan=json.loads((D/'global-checker-guard-selected-slices.json').read_text())
    reps=[bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    colors=[sorted({solved[i] for i in s}) for s in S]
    perms=[bytes(S[t].index(inv(m)[i]) for m in moves for i in S[t]) for t in range(2)]
    source0=pack(bytes.fromhex(meta['fixed_palette']))
    h=source['minimum_price_histogram_through_17']
    pop=239500800*369600*11520
    reports=[]
    with tempfile.TemporaryDirectory(prefix='fto-right-atlas-') as td:
        td=Path(td);exe=td/'dp'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_suffix('.cpp')),
                        '-o',str(exe)],check=True,timeout=30)
        run=monotonic()
        for sid in (range(24) if args.all else [12]):
            targets=[set(),set()]
            for p,c in group_actions():
                t=next(t for t in range(2) if {p[i] for i in S[0]}==set(S[t]))
                ci=inv(c)
                d={p[i]:ci[v] for i,v in zip(S[0],reps[sid])}
                q=pack([colors[t].index(d[i]) for i in S[t]])
                assert q not in targets[t]
                targets[t].add(q)
            assert list(map(len,targets))==[288,288]
            with (td/'in').open('wb') as f:
                f.write(allow)
                for t in range(2):
                    f.write(perms[t])
                    f.write(struct.pack('<Ii',source0 if t==0 else 0,len(targets[t])))
                    for p in sorted(targets[t]):f.write(struct.pack('<I',p))
            subprocess.run([str(exe),str(td/'in'),str(td/'out')],check=True,timeout=30)
            vals={(int(s),int(k)):(int(n),int(mx)) for s,k,n,mx in
                  (line.split() for line in (td/'out').read_text().splitlines())}
            assert len(vals)==32
            rows=[]
            for k in range(16):
                d=23-k
                n=sum(h[:d+1]) if d<=17 else source['budgets']['23']['states']
                f0,f1=vals[0,k][0],vals[1,k][1]
                rows.append(dict(suffix=k,source_budget=d,source_upper=n,
                                 preserving_words=f0,swapping_words_max=f1,
                                 preserving_words_max=vals[0,k][1],
                                 uniform_upper=n*(vals[0,k][1]+f1),upper=n*(f0+f1)))
            upper=sum(r['upper'] for r in rows)
            uniform=sum(r['uniform_upper'] for r in rows)
            reports.append(dict(slice=sid,upper=upper,uniform_upper=uniform,population=pop,
                                fraction=upper/pop,rows=rows))
        native=monotonic()-run
    result=dict(source_minimum=source['minimum_diagonal_price'],reports=reports,
        native_seconds=round(native,3),total_seconds=round(monotonic()-start,3),
        scope='One frozen frame-zero diagonal source; arbitrary additive right suffix and any '
              'paired symmetry. All side-swapping inputs relaxed to the most favorable balanced '
              'palette separately at each length. No seam discount or other source atlas.')
    name='global-checker-right-atlas-projection'+('-all' if args.all else '')
    (D/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='reports'},indent=2))
    print('slice upper bounds',[(r['slice'],r['upper']) for r in reports])
if __name__=='__main__':main()
