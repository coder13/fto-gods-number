"""Fixed-side complete B blocks in every directed stripe, at total cost 23."""
from global_checker_fresh_stripes import reps,apply
from global_checker_swap_stripes import oriented,g,solved,play,trits,require,moves,identity,B,ROOT
from global_checker_rectangle_membership import inv,A,bank,sites
from global_checker_near_membership import marks
from global_checker_reverse_rows import valid
from collections import Counter
from time import perf_counter
import re,sys

def edge(x):return bytes(i-24 for i in x[24:36])
def table(p):return p+bytes(256-len(p))
def sig(x):return bytes(i-24 for i in oriented(x))
def conjugator(p):
    t=table(p)
    b=inv(p)
    return lambda x:b.translate(table(x)).translate(t)

def schedule():
    side,_=reps()
    d=edge(g)
    ops=[]
    for p,c in side:
        im=conjugator(edge(p))(d)
        require(im in (d,inv(d)),'orientation')
        ops.append((conjugator(edge(c)),im!=d))
    turns=list(map(conjugator,map(edge,moves)))
    found={}
    q=[]
    def add(k,w,a):
        if k in found:return
        back=inv(k)
        keys={f(back if flip else k) for f,flip in ops}
        require(k in keys and all(z not in found for z in keys),'orbit')
        i=len(q)
        for z in keys:found[z]=i
        q.append((k,w,a,len(keys)))
    for a in range(81):add(sig(play(solved,trits(a))),(),a)
    for k,w,a,_ in q:
        for m,f in enumerate(turns):add(f(k),(m,)+w,a)
    require(len(found)==246400 and len(q)==10568,'census')
    for k,w,a,n in q:
        x=play(solved,list(w)+trits(a))
        require(sig(x)==k and len({sig(apply(x,t)) for t in side})==n,'replay')
    return q

def shell():
    text=(ROOT/'lean/Fto/ShellData.lean').read_text()
    pages=[int(x,16) for x in re.findall('0x[0-9a-f]+',text) if len(x)>4000]
    require(len(pages)==720,'pages')
    rows=[(p>>(j*1051))&((1<<1051)-1) for p in pages for j in range(16)]
    require(len(set(x%(1<<48) for x in rows))==11520,'perms')
    return rows

def mul(x,p):return p.translate(table(x))

def banks():
    rows=shell()
    ag,bg=bank(A),bank(B)
    undo={p[:24]:inv(p) for p in bg}
    require(len(undo)==11520,'B')
    tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
    def code(p):return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
    index={x%(1<<48):x>>160 for x in rows}
    require(set(index)==set(map(code,ag)),'A')
    def build(a,d):
        t=play(identity,trits(a))
        return [p for p in ag if d>=11 or index[code(mul(t,p))]>>(81*d+a)&1]
    return build,undo

def run():
    from global_checker_stabilizer_panel import stabilizer,PAIRS,S
    from global_checker_stabilizer_rows import table as classes
    start=perf_counter()
    q=schedule()
    build,undo=banks()
    # Compute trit-specific permitted moves once; the opening is irrelevant.
    ag=bank(A)
    tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
    def code(p):return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
    prices={x%(1<<48):x>>160 for x in shell()}
    # Transport each total corner back to the zero-trit action.
    whole={code(p):p[:24] for p in ag}
    raw={p[:24]:p for p in ag}
    costs={}
    for a in range(81):
        back=inv(play(identity,trits(a))[:24])
        costs[a]=[[] for _ in range(12)]
        for c,r in prices.items():
            p=raw[mul(back,whole[c])]
            for d in range(6,12):
                if d==11 or r>>(81*d+a)&1:costs[a][d].append(p)
    for d,total in enumerate([63777,283888,764355,930631,933088,933120],6):
        require(sum(len(costs[a][d]) for a in costs)==total,'cost histogram')
        require(build(0,d)==ag or set(build(0,d))==set(costs[0][d]),'budget')
    pairB=[(v,sites[j]) for i,v in enumerate(sites) if i<(j:=0x840b132a6579>>(4*i)&15)]
    left=stabilizer(ag,sites,pairB)
    right=stabilizer(bank(B),S,PAIRS)
    _,cl=classes()
    def overlap(h,k):
        return len({cl[x] for x in h}&{cl[x] for x in k})>1
    setup=perf_counter()
    stats=Counter()
    records=[]
    ctr=Counter()
    for z,w,a,n in q:
        lab=play(identity,list(w)+trits(a))
        y=mul(solved,lab)
        d=min(11,12-len(w))
        permitted=costs[a][d]
        h,k=left(y),right(y)
        tied=overlap(h,k)
        mode=(len(h),len(k),d)
        if tied or not ctr[mode]:
            view=set()
            for p in permitted:
                state=mul(lab,p)
                norm=mul(state,undo[state[:24]])
                view.add(mul(solved,norm))
            size=len(view)
            require(tied or size==len(permitted),'separation')
            stats['expanded']+=1
            stats['checks']+=len(permitted)
        else:size=len(permitted)
        ctr[mode]+=1
        stats['raw']+=n*len(permitted)
        stats['blocks']+=n*size
        stats['tied']+=int(tied)
        stats['groups']+=n
        records.append((z.hex(),''.join(format(m,'x') for m in w) or '-',a,n,len(permitted),size))
    print(stats,'min',min(v[-1] for v in records),'mass',stats['blocks']*933120,'missing blocks',33659265024000000-stats['blocks'])
    print('setup',setup-start,'count',perf_counter()-setup)
    if len(sys.argv)>1:
        with open(sys.argv[1],'x') as f:
            for v in records:print(*v,sep='\t',file=f)
if __name__=='__main__':run()
