"""Check every projected match by replay on the native puzzle."""
from global_checker_all_stripes import *
from global_checker_rectangle_membership import btrits
from model import frames,allow,group_actions,undo
from pathlib import Path
import subprocess,tempfile

def run(first=None):
    start=perf_counter()
    batch=sys.argv[sys.argv.index('--batch')+1] if '--batch' in sys.argv else None
    if batch:require(first is None and '--four' not in sys.argv and '--seven' not in sys.argv and all(c in '0123456789abcdef' for c in batch),'batch')
    labels=[c[:60] for p,c in group_actions() if p==identity]
    require({mul(c,solved) for c in labels}==set(frames),'frames')
    labels=sorted(labels,key=lambda c:c.index(24))
    require(all(c[i+24]==24 for i,c in enumerate(labels)),'labels')
    zone=bytes(range(24,36))+bytes(sites)
    def red(p):return bytes(zone.index(p[i]) for i in zone)
    tr=[red(play(identity,btrits(i))) for i in range(81)]
    rings=sorted(tuple(i for i in range(12) if moves[m][i+24]!=i+24) for m in B)
    for a in A:
        opp=[b for b in B if all(moves[a][i]==i for i in range(24,36) if moves[b][i]!=i)]
        require(len(opp)==1 and mul(moves[a],moves[opp[0]])==mul(moves[opp[0]],moves[a]),'commuting')
    e=bytes(24+i for i in (6,3,1,4,2,7,5,0,10,8,9,11))
    if '--inverse' in sys.argv:e=bytes(24+i for i in inv(bytes(j-24 for j in e)))
    target=solved[:24]+e+solved[36:]
    data=[*map(red,moves),*tr,*labels,*rings,allow,mul(solved if first is None else play(solved,[first]),zone)]
    def trial(exe,y):
        rows=data+[mul(y,zone)]
        four='--four' in sys.argv
        args=['--batch',batch] if batch else [z for z in sys.argv if z in ('--seven','--four')]
        raw=subprocess.check_output([exe]+args,input=' '.join(str(i) for p in rows for i in p).encode())
        print('native elapsed including compile',perf_counter()-start)
        out=set()
        for line in raw.splitlines():
            d,v,w=map(int,line.split())
            if four:
                if d!=3:continue
                w,lead=divmod(w,2048)
            pre=[int(c,16) for c in (format(w,'08x') if batch else hex(w)[3:])]
            if first is not None:
                if len(pre)!=(7 if "--seven" in sys.argv else 6) or not allow[16*first+pre[0]]:continue
                pre.insert(0,first)
            suffix=[]
            for _ in range(d):
                v,s=divmod(v,2048)
                i,a=divmod(s,16)
                suffix+=[a^8]+undo(btrits(i))
            require(v==0,'decode')
            length=len(pre)
            if four:
                pre+=btrits(lead//16)+[lead%16]
                d+=1
            goal=mul(play(y,undo(suffix)),zone)
            hits=0
            for j,f in enumerate(frames):
                x=play(f,pre)
                if 24 not in [x[i+24] for i in range(12)]:raise ValueError('edge')
                reduced=mul(x,zone)
                if batch and goal[0] not in [reduced[i] for i in next(r for r in rings if 0 in r)]:continue
                for i,t in enumerate(tr):
                    if mul(reduced,t)!=goal:continue
                    word=pre+btrits(i)+suffix
                    z=play(f,word)
                    require(mul(z,zone)==mul(y,zone),'native')
                    out.add((d,j,length,''.join(format(k,'x') for k in word)))
                    hits+=1
            require(hits,'fingerprint collision')
        return sorted(out)
    with tempfile.TemporaryDirectory() as tmp:
        exe=tmp+'/probe'
        subprocess.run(['c++','-O3','-std=c++17','global_checker_reverse3.cpp','-o',exe],check=True)
        result=trial(exe,target)
        print('matches',len(result),'lengths',Counter((d,n,len(w)) for d,j,n,w in result),'time',perf_counter()-start)
        if len(sys.argv)>1:Path(sys.argv[1]).write_text(''.join(' '.join(map(str,x))+'\n' for x in result))
if __name__=='__main__':run(int(sys.argv[sys.argv.index('--first')+1]) if '--first' in sys.argv else None)
