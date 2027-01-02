"""Literal overlap of ProjectedPalette's 15 B families with the native projected pack."""
from projected_count import *
from collections import Counter,defaultdict
import json,ast,random
from extend23 import check,rename
from model import group_actions
def inv(x):return bytes(x.index(i) for i in identity)
def decode(w):return tuple(int(i,16) for i in w)
def toint(v):return int(''.join(format(i,'x') for i in v),16)
def unpack(v):return tuple(int(i,16) for i in f'{v:012x}')
def sel(x):return step(c,step(x,p))
def get_data():
    source=(repo/'upper/construct23/ProjectedPalette.lean').read_text()
    ent=ast.literal_eval(source.split('def entrance ',1)[1].split('#',1)[1].split(' :',1)[0].strip())
    assert len(ent)==15
    u=tuple(undo([13,9,13,9,10]))
    assert u==decode('21515')
    return ent,u
def packdata():
    g=defaultdict(dict)
    for row in (here/'projected-pack.tsv').read_text().splitlines():
        e,k,w=row.split()
        g[int(e,16)][int(k,16)]=w
    assert len(g)==67501 and sum(map(len,g.values()))==236023
    return g
def edge_key(v,ts):
    return toint(min(bytes(t[i]-24 for i in v) for t in ts))
def main():
    ent,u=get_data();g=packdata()
    end=End(B)
    uperm=play(identity,u)
    extra=[];total=0
    random.seed(20270102)
    for i,anchor in enumerate(ent):
        a=play(identity,anchor);anchorstate=step(frame,a)
        assert all(anchorstate[j]==frame[j] for j in side)
        # After fixing the corner key, the two centers are independent of the B trit.
        by=defaultdict(list)
        for j,t in enumerate(end.trit):
            h=step(step(a,t),uperm)
            e=edge_key(h[24:36],end.trit)
            if e in g:by[e].append(j)
        count=0
        print(i,'eligible trits',sum(map(len,by.values())),'cosets',len(by),'signatures',sum(len(g[e]) for e in by),flush=True)
        for e,js in by.items():
            # Check disjointness or collisions on the 11,520 visible opposite palettes.
            matches=0
            for ci,core in enumerate(end.core):
                h=uperm.translate(core+bytes(196)).translate(a+bytes(196))
                r=end.core[end.corner[h[:24]]]
                y=bytes(frame[h[j]] for j in other)
                base=bytes(frame[r[j]] for j in other)
                # Encode the joint pair of 12-color strings. Equality partitions the 11,520 tests.
                if ci==0:pairs=defaultdict(list)
                digits={};key=bytes(digits.setdefault(v,len(digits)) for v in base+y)
                pairs[key].append(ci)
            remaining=set(pairs)
            sampled=[]
            for k,w in g[e].items():
                if not remaining:break
                perm=unpack(k)
                agreement={q for q in remaining if bytes(q[d] for d in perm)==q[12:]}
                for q in sorted(agreement):
                    if len(sampled)<3:sampled.append((pairs[q][0],w))
                    matches+=len(pairs[q])
                remaining-=agreement
            count+=matches*len(js)
            for ci,w in sampled:
                # Reconstruct a concrete original B key for a matching endpoint.
                jj=js[0];b=end.path(81*ci+jj)
                word=anchor+b+list(u);x=play(frame,word)
                v=play(identity,decode(w))
                h=step(play(identity,word),inv(v))
                kk=end.corner[h[:24]]
                jj2,=[m for m,t in enumerate(end.trit) if t[24:36]==h[24:36]]
                word2=end.path(81*kk+jj2)+list(decode(w))
                assert play(frame,word2)==x
                for path in (word,word2):check(sel(x),rename(p,undo(path)),21)
        extra.append(dict(anchor=i,matches=count,new=933120-count,trits=sum(map(len,by.values())),cosets=len(by)))
        total+=count
    pack=int((here/'projected-count.tsv').read_text().splitlines()[-1].split()[-1])
    result=dict(prior=pack,palette=15*933120,intersection=total,union=pack+15*933120-total,per_anchor=extra)
    assert extra[0]['matches']==933120
    print({k:v for k,v in result.items() if k!='per_anchor'})
    (here/'projected-intersection.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
