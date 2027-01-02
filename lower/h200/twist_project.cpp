// Instrument the exact small-ball code. Its original entry is unused.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main reference_main
#include "twist_ball_fast.cpp"
#undef main
#pragma GCC diagnostic pop
#include <numeric>
using Code=uint64_t;
struct Project {
    string name;
    unordered_set<Code> keys;
    U probes[2]{};
    U hits[2]{};
    // Mixed-radix codes for each component. An exact 19-bit edge class
    // index is allocated at runtime. The corner row uses 14 bits.
    int kind;
    Project(string n,int k):name(n),kind(k){}
};
unordered_map<U,U> corners,edges;
int A[12],Bsites[12];
U fact[13];
U edge_id(const Row& x){
    U k=0;
    for(int j=24;j<36;j++)k=16*k+x[j]-24;
    return edges.try_emplace(k,edges.size()).first->second;
}
U corner_id(const Row& x){
    // Two sticker colours determine an oriented corner.
    U k=0;
    for(int j=0;j<24;j+=4)k=64*k+8*x[j]+x[j+1];
    return corners.at(k);
}
// Rank a centre assignment by the positions of the first colour,
// then the relative positions of the second and third.
array<U,3> ranks(const Row& x,int* sites){
    array<int,12> s;
    for(int i=0;i<12;i++)s[i]=x[sites[i]];
    array<U,3> r{};
    for(int j=0;j<3;j++){
        int v=*min_element(s.begin(),s.begin()+12-3*j),n=0,k=0;
        for(int i=0;i<12-3*j;i++)if(s[i]==v){
            n++;
            if(i>=n)r[j]+=fact[i]/fact[n]/fact[i-n];
        }else s[k++]=s[i];
        check(n==3);
    }
    return r;
}
using Wide=__uint128_t;
Wide lut[9][256]{};
void matrix(){
    Wide col[72]{};
    for(int i=0;i<70;i++){
        U a,b;
        cin>>a>>b;
        check(cin&&a<64);
        col[i]=(Wide(a)<<64)|b;
    }
    for(int j=0;j<9;j++)for(int k=0;k<256;k++)
        for(int i=0;i<8;i++)if(k&(1<<i))lut[j][k]^=col[8*j+i];
}
struct Packed { U hi,lo; bool operator==(const Packed& b)const{return hi==b.hi&&lo==b.lo;} };
struct Hasher { size_t operator()(Packed k)const{return k.hi^k.lo;} };
struct Codes {array<U,10> proj; Packed full;};
Codes codes(const Row& x){
    U e=edge_id(x),c=corner_id(x);
    auto a=ranks(x,A),b=ranks(x,Bsites);
    U ca=(a[0]*84+a[1])*20+a[2],cb=(b[0]*84+b[1])*20+b[2];
    U ec=e*11520+c;
    U pair=(ec*220+a[0])*220+b[0];
    Wide input=Wide(ec*369600+ca)*369600+cb,output=0;
    for(int i=0;i<9;i++)output^=lut[i][(input>>(8*i))&255];
    return {{e*369600*369600+ca*369600+cb,
            ec,ec*220+a[0],pair,ec*369600+ca,(ec*369600+ca)*220+b[0],
            ((ec*369600+ca)*220+b[0])*47+b[1]%47,
            U(output>>50),U(output>>46),U(output>>38)},
            {U(output>>64),U(output)}};
}
int main(){
    int d;cin>>d; check(d<=6);
    Row root=readrow();flip=readrow();
    for(auto& m:moves)m=readrow();
    for(auto& g:G){
        g.p=readrow();cin>>g.m;
        for(auto& c:g.c)c=readrow();
    }
    Row mid=readrow(),left=readrow(),right=readrow();
    for(int& a:A)cin>>a;
    for(int& b:Bsites)cin>>b;
    for(int i=0;i<11520;i++){U v;cin>>v;corners[v]=i;}
    check(cin&&corners.size()==11520);
    matrix();
    fact[0]=1;
    for(int i=1;i<=12;i++)fact[i]=i*fact[i-1];
    Set seen;
    vector<Row> front{key(root,lookup(root))};
    seen.insert(front[0]);
    for(int j=0;j<d;++j){
        vector<Row> next;
        for(auto& x:front){
            auto& o=lookup(x);
            for(int i=0;i<16;i++){
                auto y=key(x,o,i);
                if(seen.insert(y).second)next.push_back(y);
            }
        }
        front.swap(next);
    }
    for(int ctrl=0;ctrl<2;ctrl++){
        if(ctrl)for(auto x:{mid,left,right})seen.insert(key(x,lookup(x)));
        vector<Project> proj;
        for(string s:{"body","EC","ECa","ECab","ECA","ECAb","ECAb2","h20","h24","h32"})
            proj.emplace_back(s,proj.size());
        unordered_set<Packed,Hasher> exceptions;
        Set direct;
        for(auto& x:seen){
            auto k=codes(x);
            for(auto& p:proj)p.keys.insert(k.proj[p.kind]);
        }
        U exact=0;
        for(auto& x:seen){
            auto& o=lookup(x);
            for(int m=16;m>=0;m--)if(m==16||(o.mask&(1u<<m))){
                auto y=key(x,o,m,true);
                bool full=seen.count(y);
                exact+=full;
                if(full)direct.insert(y);
                auto k=codes(y);
                if(proj[7].keys.count(k.proj[7]))exceptions.insert(k.full);
                for(auto& p:proj){
                    p.probes[m!=16]++;
                    bool positive=p.keys.count(k.proj[p.kind]);
                    check(!full || positive);
                    p.hits[m!=16]+=positive;
                }
            }
        }
        // Recompute full mapped ranks in a separate pass. Never discard
        // any stored row merely because a projected key repeats.
        Set replay;
        for(auto& x:seen)if(exceptions.count(codes(x).full))replay.insert(x);
        check(replay==direct);
        check(edges.size()<=416888);
        check(ctrl?exact>0:exact==0);
        if(!ctrl){
            cout<<d<<" states "<<seen.size()<<" probes "<<proj[0].probes[0]<<" "<<proj[0].probes[1]<<" exact "<<exact<<"\n";
            for(auto& p:proj)cout<<p.name<<" "<<p.keys.size()<<" "<<p.hits[0]<<" "<<p.hits[1]<<"\n";
        }else cout<<"seeded exact "<<exact<<"\n";
    }
}
