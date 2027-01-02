"""Audit the explicit nested region and the larger two-loop bank in MultiBody.lean."""
import argparse,hashlib,json,re,sys,time
from itertools import product
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT/'lower/h200')]
from model import solved,play,undo,frames
from extend23 import check

p=argparse.ArgumentParser()
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
t=time.monotonic()
raw=(HERE/'MultiBody.lean').read_bytes();text=raw.decode()
atoms=json.loads(re.search(r'def atomWords : List \(List Move\) := (.*)',text).group(1))
middle=json.loads(re.search(r'def middleWords : List \(List Move\) :=\s*(\[.*?\])\s*def middleWord',text,re.S).group(1))
tails=[[]]+[[m] for m in range(16)]
# Independently enumerate all raw words through four turns.
middle_bodies={play(solved,w)[24:] for n in range(5)
               for w in product(range(16),repeat=n)
               if play(solved,w)[24:36]==solved[24:36]}
assert middle_bodies=={play(solved,w)[24:] for w in middle}
single=[[]]+atoms
double=[[]]+atoms+[x+y for x in atoms for y in atoms]
def audit(bank):
    bstates={play(solved,w) for w in bank}
    assert all(b[24:]==solved[24:] for b in bstates)
    assert all(play(solved,w)[24:36]==solved[24:36] for w in middle)
    edgekeys={play(solved,w)[24:36] for w in tails}
    bodykeys={play(solved,w)[24:] for w in middle}
    assert len(edgekeys)==len(tails) and len(bodykeys)==len(middle)
    # Every construction has a ≤23-turn inverse by the checked factor bounds.
    states=set()
    for b in bstates:
        for v in middle:
            x=play(b,v)
            for u in tails:states.add(play(x,u))
    assert len(states)==len(bstates)*len(middle)*len(tails)
    return len(bstates),len(states)
s1,n1=audit(single);s2,n2=audit(double)
extra=json.loads(re.search(r'def extraWords : List \(List Move\) :=\s*(\[.*?\])\s*def wideCorrection',text,re.S).group(1))
source=(HERE/'universal-corners/expanded/pair/bank.tsv').read_bytes()
source_words={tuple(int(c,16) for c in line.split()[1]) if len(line.split())>1 else ()
              for line in source.decode().splitlines()}
conditional=(HERE/'universal-corners/actions.tsv').read_bytes()
source_words.update(tuple(int(c,16) for c in line.split('\t')[2])
                    for line in conditional.decode().splitlines())
assert all(tuple(w) in source_words and len(w)<=18 for w in extra)
s3,n3=audit(double+extra)
assert s3==423 and n3==697527
tail2=json.loads(re.search(r'def tailWords2 : List \(List Move\) :=\s*(\[.*?\])\s*def tail2',text,re.S).group(1))
short=json.loads(re.search(r'def shortWords : List \(List Move\) :=\s*(\[.*?\])\s*def shortWord',text,re.S).group(1))
tail_edges=[play(solved,w)[24:36] for w in tail2]
assert len(tail2)==len(set(tail_edges))==177
assert tail_edges[:17]==[play(solved,w)[24:36] for w in tails]
assert all(len(w)<=2 for w in tail2)
edge3={}
for n in range(4):
    for w in product(range(16),repeat=n):
        edge3.setdefault(play(solved,w)[24:36],w)
assert len(edge3)==1585
new3=sum(len(w)==3 for w in edge3.values())
assert new3==1408
all_tail=json.loads(re.search(r'def allTailWords : List \(List Move\) :=\s*(\[.*?\])\s*def edgeRising',text,re.S).group(1))
all_keys=[play(solved,w)[24:36] for w in all_tail]
assert len(all_keys)==len(set(all_keys))==1585 and set(all_keys)==set(edge3)
assert all(len(w)<=3 for w in all_tail)
# Every previous outer representative is literally the representative used
# by the depth-three bank for its edge projection.
tail_by_edge={play(solved,w)[24:36]:w for w in all_tail}
assert all(tail_by_edge[play(solved,w)[24:36]]==w for w in tail2)
short_states={play(solved,w) for w in short}
assert len(short)==len(short_states)==161
assert all(len(w)<=16 and play(solved,w)[24:]==solved[24:] for w in short)
wide_states={play(solved,w) for w in double+extra}
assert short_states<=wide_states
# For shared outer words the middle and inner projections separate by the
# same argument as nested_disjoint. All 177 depth-two entrances use the same
# representatives as allTail, so the short region is contained in depthThree.
shared=len(tails)*len(middle)*len(short_states)
combined=len(all_tail)*len(middle)*len(short_states)+n3-shared
assert shared==265489 and combined==25184983
short_count=(len(tail2)-17)*len(middle)*len(short_states)
assert short_count==2498720
# Independent geometric replay of deterministic representative constructions.
samples=0
for idx in range(32):
    k=(double+extra)[(idx*71+3)%len(double+extra)]
    v=middle[(idx*5+1)%len(middle)]
    u=tails[(idx*7+2)%len(tails)]
    w=k+v+u
    assert len(w)<=23
    state=play(solved,w)
    assert check(state,undo(w)) in frames
    samples+=1
r=dict(source_sha256=hashlib.sha256(raw).hexdigest(),
       tails=len(tails),middle=len(middle),raw_middle_bodies=len(middle_bodies),
       single=dict(words=len(single),distinct_bank_states=s1,distinct_full_states=n1),
       double=dict(words=len(double),distinct_bank_states=s2,distinct_full_states=n2),
       wide=dict(words=len(double+extra),distinct_bank_states=s3,distinct_full_states=n3,
                 extra_words=len(extra),source_sha256=hashlib.sha256(source).hexdigest(),
                 conditional_source_sha256=hashlib.sha256(conditional).hexdigest()),
       depth_three=dict(raw_words=sum(16**n for n in range(4)),
                        distinct_edge_projections=len(edge3),additional_edges=new3,
                        additional_states_by_product=new3*len(middle)*len(short_states),
                        explicit_certified_product=len(all_tail)*len(middle)*len(short_states),
                        scope='Lean checks coverage and injectivity of the explicit product. Native enumeration additionally checks completeness of the depth-three edge projection list.'),
       combined_native_overlap=dict(wide_vs_depth_three=shared,
                                    short_region_in_depth_three=True,
                                    union=combined,
                                    scope='Native checked representative equality and inner-state inclusion, with Lean nested separation. The exact union count is not itself kernel checked.'),
       short_region=dict(new_tails=len(tail2)-17,inner=len(short_states),
                         distinct_full_states=short_count,
                         disjoint_combined=n3+short_count),
       max_constructed_cost=max(map(len,double+extra))+max(map(len,middle))+max(map(len,tails)),
       geometric_controls=samples,seconds=round(time.monotonic()-t,3),
       scope='Fixed solved frame, labelled-site states. Lean proves injectivity and coverage for the explicit examples, disjointness of the wide and short regions, and the general nested rule. Native enumeration independently checks the cardinalities. No symmetry quotient or global novelty claimed.')
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
