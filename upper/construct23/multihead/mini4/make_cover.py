from pathlib import Path
import json,itertools
base=Path('upper/construct23');data=base/'multihead/mini4';rules=json.loads((data/'rules.json').read_text());sites=(36,37,38,39,40,41,42,43,44,51,52,53)
def parts(n,xs):
 if not n:yield ();return
 a,*tail=xs
 for b,c in itertools.combinations(tail,2):
  for r in parts(n-1,[x for x in tail if x not in (b,c)]):yield ((a,b,c),)+r
chunks=[]
for b,c in itertools.combinations(sites[1:],2):
 picks=[]
 for p in parts(3,[x for x in sites[1:] if x not in (b,c)]):
  groups={x:j for j,t in enumerate(((36,b,c),)+p) for x in t}
  i=next(i for i,(_,_,_,a,aa,d,dd) in enumerate(rules) if groups[a]==groups[aa] and groups[d]==groups[dd]);picks.append(i)
 assert len(picks)==280;chunks.append(picks)
assert len(chunks)==55
for block in range(5):
 lines=['import MiniCoverBase','namespace Fto.Construct23.MiniCover','set_option maxRecDepth 30000','set_option maxHeartbeats 4000000000']
 for j in range(block*11,(block+1)*11):
  ns='['+','.join(map(str,chunks[j]))+']'
  lines.append(f'theorem chunk{j} : slice (pairAt {j}) := by\n  apply cert_slice _ {ns}\n  all_goals decide +kernel')
 lines.append('end Fto.Construct23.MiniCover')
 (base/f'MiniCover{block}.lean').write_text('\n\n'.join(lines)+'\n')
