"""Rebuild the subgroup test, projected distances and necessary capacity bounds."""
import argparse
import io
import json
import re
import subprocess
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from scan import A,B,HERE,M,ORDER,OPP,project,require
from model import moves,parity,rotations,step
from quotient import actions,direct
import structure

N=31_408_133_379_194_880_000_000
H=[1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32]+[0]*12
K=81*11520**2
D=23
CUT=11

def validate():
    require(12*N==11520*239500800*369600**2,'denominator')
    require(sum(H)==933120 and tuple(OPP)==(7,6,3,2,5,4,1,0),'axes')
    for i,m in enumerate(moves):
        for j,n in enumerate(moves):
            require((step(m,n)==step(n,m))==(j%8 in (i%8,OPP[i%8])),'normal order')
        require(all(not parity(x) for x in structure.blocks(m)[1:]),'site parity')
    perms=set()
    for r in rotations:
        c,e,a,b=structure.blocks(r)
        sigma=tuple(e[k]//3 for k in (0,3,6,9))
        perms.add(sigma)
        require(not parity(sigma) and structure.inV(b),'frame group')
        for k in range(12):
            require(e[k]//3==a[k]//3==sigma[k//3] and
                    (e[k]-e[k-k%3])%3==k%3,'frame triples')
        require({step(r,moves[j]) for j in A}=={step(moves[j],r) for j in A},'H transport')
    require(len(perms)==12,'frame separation')


def cpp(directory,name):
    exe=Path(directory)/name
    subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra',str(HERE/(name+'.cpp')),
                    '-o',str(exe)],check=True)
    def call(data,*args):
        return subprocess.check_output([exe,*map(str,args)],input=data).decode().splitlines()
    return call


def edge_run(call,joint):
    data=b''.join(x[:12] for x in M+[project(r) for r in rotations])
    words,starts,all_hits,end_b,cores=[1],[1],[1],[0],[0]
    for line in call(data,*(['joint'] if joint else [])):
        kind,d,w,a,b=line.split()
        d,w,a,b=map(int,(d,w,a,b))
        seq=words if kind=='all' else starts
        require(len(seq)==d and a<=w and b<=a,'edge row')
        seq.append(w)
        if kind=='all':
            all_hits.append(a)
            end_b.append(b)
        else:
            require(kind=='core' and a==b,'core')
            cores.append(a)
    require(len(words)==len(starts)==24,'word depth')
    return dict(words=words,suffix=starts,hits=all_hits,last=end_b,core=cores)


COMMON='d all core B A K L wide coreA coreL labelK labelL p01 p02 p12 p03 p13 p23 fixed loose coreFixed coreLoose pairs corePairs BV'.split()
JOINT='d all A Q coreQ labelQ'.split()
def ends_run(call,edge,joint):
    cols=[B.index((i-36)//3) if i>=36 and (i-36)//3 in B else 0 for i in ORDER]
    data=b''.join(M+[project(r) for r in rotations])+' '.join(map(str,cols)).encode()
    cols=JOINT if joint else COMMON
    out={n:[0] for n in cols}
    for line in call(data,CUT,*(['joint'] if joint else [])):
        x=dict(zip(cols,map(int,line.split()),strict=True))
        k=x['d']
        require(k==len(out['d']) and x['all']==edge['last'][k],'independent edge mass')
        if not joint:
            require(x['core']==edge['core'][k],'independent core mass')
            require(x['K']<=x['L']<=x['pairs']<=x['fixed']<=x['loose']<=x['BV']<=x['all'],
                    'nested tests')
            require(all(x['K']+6*x[j]==x['L'] for j in cols[12:18]),'pair symmetry')
        for key,v in x.items():out[key].append(v)
    require(len(out['d'])==CUT+1,'missing row')
    return out


def profile(edge,ends,cores,limit):
    # Any prefix can be replaced by a shortest normal word to that block
    # position. A pure A end in such a word has minimal length in H.
    # Beyond CUT, forget B only after removing both A ends.
    # An A suffix after B may not start on its commuting opposite,
    # since our normal order puts A first. At most six choices at
    # its first step and at every later step. The pure H term is separate.
    hs=[sum(min(6**k,H[k]) for k in range(d+1)) for d in range(D+1)]
    prefix=[]
    for d in range(D+1):
        simple=sum(H[:d+1])+sum((ends[j] if j<=CUT else edge['last'][j])*hs[d-j]
                         for j in range(1,d+1))
        mixed=sum(H[:d+1])+sum(ends[j]*hs[d-j] for j in range(1,min(d,CUT)+1))
        for k in range(1,d+1):
            z=cores[k] if k<=CUT else edge['core'][k]
            mixed+=z*sum(H[i]*hs[d-i-k] for i in range(max(0,CUT+1-k),d-k+1))
        prefix.append(min(simple,mixed,sum(edge['hits'][:d+1]),limit))
    fixed={}
    adaptive={}
    for length in range(20,D+1):
        # Indices are the maximum number of unrestricted turns.
        fixed[length]=[prefix[length-j]*sum(edge['words'][:j+1]) for j in range(length+1)]
        adaptive[length]=[sum(edge['suffix'][u]*prefix[length-u] for u in range(j+1))
                          for j in range(length+1)]
    return dict(prefix=prefix,fixed=fixed,adaptive=adaptive)


def bfs(call):
    data=actions()
    runs={}
    for n in [48,12]:
        # Pass only the requested symmetry records. The program reads
        # any following bytes as optional native scramble queries.
        first,*rows=call(data[:31*(16+n)],n)
        v=list(map(int,first.split()[1:]))
        require(v[0]==n and v[3]==73920*18480,'projection size')
        labs=[list(map(int,x.split()[1:])) for x in rows]
        require([x[0] for x in labs]==list(range(len(labs))),'depth order')
        require(sum(x[1] for x in labs)==v[2] and sum(x[2] for x in labs)==v[3],'projection mass')
        runs[n]=dict(sizes=v,layers=labs)
    hist=[x[2] for x in runs[48]['layers']]
    require(hist==[x[2] for x in runs[12]['layers']],'symmetry disagreement')
    require(direct(4)==hist[:5],'independent direct check')
    require(len(hist)==11 and hist[-1]==5050316,'two-hexagon result')
    return runs


def audit():
    validate()
    out=io.StringIO()
    with redirect_stdout(out):structure.main()
    with TemporaryDirectory() as root:
        q=bfs(cpp(root,'quotient'))
        ec=cpp(root,'edge')
        base=edge_run(ec,False)
        joint=edge_run(ec,True)
        end=cpp(root,'ends')
        r=ends_run(end,base,False)
        z=ends_run(end,joint,True)
    require(not any(r['labelK'][1:8]) and r['labelL'][1:8]==[0]*6+[96]
            and z['labelQ'][1:8]==[0]*6+[48],'first mixed returns')
    require(joint['suffix']==base['suffix'] and joint['words']==base['words'],'language')
    # For two distinct pairs the same K words survive. Charge them only once.
    union=[6*y-5*x for x,y in zip(r['K'],z['Q'],strict=True)]
    require(all(x>=y for x,y in zip(union,z['Q'])),'Q inclusion')
    coarse=3240*20*11520*369600
    require(coarse*73920*18480==N*12,'quotient fibre')
    options={
        'K':(r['K'],r['coreA'],K),
        'L_one':([a+b for a,b in zip(r['K'],r['p13'])],r['coreL'],20*K),
        'L_six':(r['L'],r['coreL'],115*K),
        'two_pairs':(r['pairs'],r['corePairs'],1198*K),
        'proper_fixed':(r['fixed'],r['coreFixed'],81*11520*23040*369600),
        'proper_rotated':(r['loose'],r['coreLoose'],81*11520*23040*369600),
        'free_B':(r['A'],r['coreA'],81*11520*369600),
        'free_A':(r['B'],base['core'],K*369600),
        'both_free':(r['all'],base['core'],81*11520*369600**2)}
    p={lab:profile(base,*args) for lab,args in options.items()}
    for lab,last,limit in [('Q_one',z['Q'],800*K),('Q_six',union,6*800*K),
                           ('two_hexagons',z['A'],coarse)]:
        # No A-centre condition is assumed on the stripped joint cores.
        p[lab]=profile(joint,last,joint['core'],limit)
    require(2*p['proper_rotated']['adaptive'][23][14]<N,'proper subgroup budget')
    require(2*p['Q_six']['fixed'][23][14]<N,'joint budget')
    require(p['Q_one']['adaptive'][23][14]<N,'adaptive joint budget')
    require(p['two_hexagons']['prefix'][16]<coarse,'all-finish cost')
    source=(HERE/'BlockCosts.lean').read_text()
    expected={'suffix':base['suffix'][:16],
              **{k:p[v]['prefix'][8:][::-1] for k,v in
                 [('paired','L_six'),('joint','Q_one'),('proper','proper_rotated')]}}
    for key,values in expected.items():
        line=re.search(r'^def '+key+r' : List Nat := (\[.*\])$',source,re.M)
        require(line and json.loads(line[1])==values,'Lean table mismatch '+key)
    require(sum(joint['hits'][:17])==216753912153993 and
            p['Q_six']['prefix'][9]==2046199 and sum(base['words'][:15])==4912740463086369,
            'Lean constants')
    return dict(structure=out.getvalue().splitlines(),distances=q,edge=base,
                joint_edge=joint,ends=r,joint=z,profiles=p,positions=N)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='create missing tables')
    a=parser.parse_args()
    result=audit()
    raw=json.dumps(result,sort_keys=True,indent=1)+'\n'
    dest=HERE/'results.json'
    if a.write and not dest.exists():dest.write_text(raw)
    require(dest.read_text()==raw,'inconsistent evidence')
    print(*result['structure'],sep='\n')
    for name,v in result['profiles'].items():
        cutoffs=[next((j for j,t in enumerate(v['adaptive'][d]) if t>=N),None)
                 for d in range(20,24)]
        print(name,'through 9',v['prefix'][9],'adaptive floors',cutoffs,
              '23 at 14 and 15', [round(x/N*100,4) for x in v['adaptive'][23][14:16]])
