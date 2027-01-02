"""Recompute the adjacent-rule inventory bound certified by TraceCapacity.lean."""
import argparse, hashlib, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import allow, moves, step

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    low={0,1,2,4}
    for m in range(16):
        choices=[i for i in range(16) if allow[16*m+i]]
        if sum(i%8 in low for i in choices)!=6 or sum(i%8 not in low for i in choices)!=(8 if m%8 in low else 6):
            raise ValueError('transition table')
    u=v=1;paths=[1]
    for n in range(1,24):
        paths.append(8*u+8*v)
        u,v=6*u+8*v,6*u+6*v
    # Verify short layers by direct enumeration of the native acceptance bits.
    layer=[()]
    for n in range(1,5):
        layer=[w+(m,) for w in layer for m in range(16)
               if not w or allow[16*w[-1]+m]]
        if len(layer)!=paths[n]:raise ValueError('enumeration')
    def pairs(n):
        return sum(paths[i]*paths[j] for i in range(n+1) for j in range(n+1-i))
    cap=sum(paths[:14])+3*(5136*pairs(13)+6736*pairs(12)+93084*pairs(11))
    domain=2759049216000*136604160000
    if cap!=116776729649629109781 or 3000*cap>=domain:raise ValueError('bound')
    result=dict(paths_by_length=paths,fixed_frame_upper=cap,domain=domain,
                twelve_frame_fraction=12*cap/domain,
                previous_same_face_bound=274195737287563287845,
                scope='One short inventoried center action, with arbitrary surrounding scrambles normalized by the certified adjacent rules. '
                      'The kernel inventory and legal-product domain remain computational inputs. '
                      'This does not bound unrestricted 23-turn coverage.')
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({k:result[k] for k in ('fixed_frame_upper','twelve_frame_fraction')}))
if __name__=='__main__':main()
