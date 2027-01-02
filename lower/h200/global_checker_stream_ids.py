"""Instrument an immutable scanner in a temporary directory. Apple ARM64."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from subprocess import run,PIPE
from model import frames,play,undo
from extend23 import check
from global_checker_rectangle_membership import sites
from time import perf_counter
import sys,json
d=Path(sys.argv[1]).resolve()
s=(d/'update.cpp').read_text()
assert sha256(s.encode()).hexdigest()=='17a54204d49d7b0a64a6ccd2eda63eefb3895e72c102cfdd69eb9c16dccb1015'
s=s[:s.index('int main(')].replace('uint64_t masks[369600]', 'uint64_t masks[4096]')
s=s.replace('void join(','''int mode; long long wanted; size_t idx,stop;
vector<pair<unsigned,unsigned>> ids;
void join(''').replace('    probes++;','''    if(mode==2){
        while(idx<stop && ids[idx].second<products){
            wanted=ids[idx].second;
            check(wanted>=products-(hi-lo));
            cout<<ids[idx].first<<" "<<wanted<<" ";idx++;
            choice[missing]=pool[t[missing]][block[missing]][hi-(products-wanted)];
            cout<<job<<" ";
            for(int i=0;i<=last;i++){cout<<word(choice[i]);if(i<last)cout<<"0123456789abcdef"[turn[i]];}
            cout<<"\\n";
        }
        return;
    }
    probes++;''')
s=s[:s.index('      check(ix')] + '''
      check(ix&&c>=0); if(ix>4096)continue;
      auto& a=masks[ix-1][c>>6];auto bit=1ULL<<(c&63);
      if(!(a&bit)){
        a|=bit;
        if(mode==1)ids.emplace_back((ix-1)*11520+c,products-(hi-it));
      }
    }
}
''' + s[s.index('void walk('):]
s+=r"""
struct Job{C c;P p;int l,n;array<int,4> a,h;array<int,5> r;};
int main(){
 setup();for(int i=0;i<9;i++)readp(goal);
 for(auto a:core)wide.push_back(loadp(a));initC();
 vector<Job> jobs;
 for(int j=0;j<1024;j++){
   Job x{};cin>>job>>x.l>>x.n;check(job==j);x.c=readc();readp(x.p);
   for(int i=0;i<x.n;i++)cin>>x.a[i];
   for(int i=0;i<x.n;i++)cin>>x.h[i];
   for(int i=0;i<=x.n;i++)cin>>x.r[i];
   jobs.push_back(x);
 }
 auto scan=[&](int j){
   job=j;auto& x=jobs[j];initial=x.c;start=x.p;last=x.n;
   copy(x.a.begin(),x.a.end(),turn);copy(x.h.begin(),x.h.end(),block);
   block[last]=4;copy(x.r.begin(),x.r.end(),t);
   for(int i=0;i<=last;i++)walk(i,0,0,x.l);
 };
 vector<long long> bounds;vector<uint64_t> reference;
 if(!getenv("RECOVER_ONLY")){
 for(int m0:{0,1,1,0,0,1}){
   mode=m0;products=0;ids.clear();bounds.clear();
   ifstream f("prior.bin",ios::binary);check(bool(f.read((char*)masks,sizeof masks)));
   auto begin=chrono::steady_clock::now();
   for(int j=0;j<1024;j++){bounds.push_back(products);scan(j);}
   check(products<(1LL<<32));
   if(mode){ofstream g("ids.bin",ios::binary);g.write((char*)ids.data(),ids.size()*8);g.close();check(bool(g));}
   cerr<<mode<<" "<<products<<" "<<ids.size()<<" "<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
   vector<uint64_t> now;
   for(auto& row:masks)now.insert(now.end(),row,row+180);
   if(reference.empty())reference=now;check(reference==now);
 }
 mode=2;check(!ids.empty());
 ifstream file("ids.bin",ios::binary);
 ifstream prior("prior.bin",ios::binary);check(bool(prior.read((char*)masks,sizeof masks)));
 vector<pair<unsigned,unsigned>> saved;
 unsigned slot,n0;
 while(file.read((char*)&slot,4)){
   check(bool(file.read((char*)&n0,4)));check(slot<4096*11520 && n0<products);
   auto& row=masks[slot/11520][(slot%11520)/64];auto bit=1ULL<<(slot%64);
   check(!(row&bit));row|=bit;saved.emplace_back(slot,n0);
 }
 check(saved==ids);ids.swap(saved);
 for(int a=0;a<4096;a++)for(int b=0;b<180;b++)check(masks[a][b]==reference[a*180+b]);
 ofstream out("bounds.bin",ios::binary);
 out.write((char*)bounds.data(),bounds.size()*8);out.close();check(bool(out));
 }else{
   ifstream file("ids.bin",ios::binary),in("bounds.bin",ios::binary);
   bounds.resize(1024);check(bool(in.read((char*)bounds.data(),8192)) && in.peek()==EOF);
   check(bounds.front()==0 && is_sorted(bounds.begin(),bounds.end()));
   unsigned a,n;
   while(file.read((char*)&a,4)){
      check(bool(file.read((char*)&n,4)));check(ids.empty()||ids.back().second<n);
      ids.emplace_back(a,n);
   }
   check(ids.size()==6722);mode=2;
 }
 for(int grouped:{0,1,1,0}){
   auto rt=chrono::steady_clock::now();
   size_t calls=0;idx=0;
   while(idx<ids.size()){
     auto n=ids[idx].second;
     int j=upper_bound(bounds.begin(),bounds.end(),n)-bounds.begin()-1;
     stop=idx+1;
     if(grouped)while(stop<ids.size() && (j==1023 || ids[stop].second<bounds[j+1]))stop++;
     products=bounds[j];scan(j);calls++;check(idx==stop);
   }
   cout.flush();
   cerr<<"recover "<<grouped<<" "<<calls<<" "<<chrono::duration<double>(chrono::steady_clock::now()-rt).count()<<endl;
 }
}
"""
with TemporaryDirectory() as tmp:
    p=Path(tmp);(p/'scan.cpp').write_text(s)
    import os
    env=os.environ.copy()
    env.pop('RECOVER_ONLY',None)
    (p/'combined-corners.in').symlink_to(d/'combined-corners.in')
    if len(sys.argv)==4:
        env['RECOVER_ONLY']='1'
        for name in ('ids.bin','bounds.bin'):(p/name).write_bytes((Path(sys.argv[3])/name).read_bytes())
    else:(p/'prior.bin').symlink_to(d/'prior.bin')
    run(['c++','-O3','-std=c++17','scan.cpp','-o','scan'],cwd=p,check=True)
    t=perf_counter()
    r=run(['./scan'],cwd=p,env=env,stdin=(d/'combined.in').open(),stdout=PIPE,stderr=PIPE,check=True)
    wall=perf_counter()-t
    starts=(d/'combined-jobs.tsv').read_text().splitlines()
    corners=[bytes(map(int,l.split())) for l in (d/'combined-corners.in').read_text().splitlines()[16:11536]]
    from model import solved
    active=[i for i in range(36,60) if i not in sites]
    from itertools import islice
    with (d.parent/'stream/exact.tsv').open() as f:rows=[int(l.split()[0]) for l in islice(f,4096)]
    t=perf_counter()
    import struct
    raw=(p/'ids.bin').read_bytes()
    ids=list(struct.iter_unpack('<II',raw))
    lines=r.stdout.decode().splitlines()
    nrows=len(ids)
    assert nrows==6722 and lines==lines[:nrows]*4
    verified={}
    for pair,l in zip(ids,lines[:nrows],strict=True):
        k,n,j,h=l.split();a,b=divmod(int(k),11520)
        assert pair==(int(k),int(n))
        frame,prefix=starts[int(j)].split()
        w=[int(m,16) for m in prefix+h]
        x=play(frames[int(frame)],w)
        assert bytes(i-24 for i in x[24:36]).hex()=='06030104020705000a08090b'
        assert all(x[i]==solved[i] for i in sites)
        assert x[:24]==corners[b] and rows[a]==int(''.join(str((0,1,2,5).index(x[i]-36)) for i in active),4)
        check(x,undo(w))
        assert x not in verified
        verified[x]=''.join(format(m,'x') for m in undo(w))
    data=''.join(x.hex()+'\t'+verified[x]+'\n' for x in sorted(verified)).encode()
    if len(sys.argv)>2:
        dst=Path(sys.argv[2])
        for name in ('ids.bin','bounds.bin'):(dst/name).write_bytes((p/name).read_bytes())
        (dst/'verified.tsv').write_bytes(data)
    print(json.dumps(dict(sha256=sha256(data).hexdigest(),ids=sha256(raw).hexdigest(),scan=r.stderr.decode().splitlines(),wall=wall,controls=len(verified),verify=perf_counter()-t)))
