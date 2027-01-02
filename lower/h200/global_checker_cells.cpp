// Count distinct normalized (A,B) outputs of two checkerboard ends.
// One pass over the surviving middles per orbit of the 960 B classes.
// The six_axis_mass enumeration and this union calculation are separate.
#define SIX_AXIS_MASS_LIBRARY
#include "six_axis_mass.cpp"
#if defined(__SSSE3__) && !defined(CELLS_SCALAR)
#include <tmmintrin.h>
#endif
namespace cells {
using namespace mass;
using Wide=__uint128_t;
string decimal(Wide x){
    return x<10?string(1,'0'+int(x)):decimal(x/10)+char('0'+int(x%10));
}
double elapsed(){
    static auto base=chrono::steady_clock::now();
    return chrono::duration<double>(chrono::steady_clock::now()-base).count();
}
constexpr int levels=9;
struct Factor { E row; U copies; };
vector<vector<Factor>> factors;
vector<U> mark(369600);
U stamp=0;
L baseKeys[levels]{},fresh[levels]{},visits=0,blocks=0,actions=0;
array<array<U,11520>,levels> weights;
array<U,4096> offset{},suffix{};

// Each six-site half has two bitplanes. A prefix determines the
// multiplicities of its possible suffixes. Order the suffixes within
// each multiplicity by their own bitplanes.
U code(E x){
    U v=0;
    for(int j=0;j<12;j++)v|=((x[j]&1)<<j)|((x[j]>>1)<<(12+j));
    return v;
}
inline U rank24(U x){
    return offset[(x&63)|((x>>6)&4032)] + suffix[((x>>6)&63)|((x>>12)&4032)];
}
void prepareIndex(){
    map<array<int,4>,U> sizes;
    array<array<int,4>,4096> hist{};
    for(U x=0;x<4096;x++){
        auto& a=hist[x];
        for(int j=0;j<6;j++)a[((x>>j)&1)+2*((x>>(j+6))&1)]++;
        suffix[x]=sizes[a]++;
    }
    U count=0;
    for(U x=0;x<4096;x++){
        array<int,4> need{};
        for(int j=0;j<4;j++)need[j]=3-hist[x][j];
        offset[x]=count;count+=sizes[need];
    }
    ck(count==369600,"balanced rank");
    E a{};int freq[4]{};U checked=0;
    auto enumerate=[&](auto&& self,int j)->void{
        if(j==12){
            U r=rank24(code(a));
            ck(r<count&&!mark[r]++,"dense rank collision");
            checked++;
            return;
        }
        for(int k=0;k<4;k++)if(freq[k]<3){
            a[j]=k;freq[k]++;self(self,j+1);freq[k]--;
        }
    };
    enumerate(enumerate,0);
    ck(checked==count,"rank census");
    fill(mark.begin(),mark.end(),0);
}
struct Perm {
#if defined(__SSSE3__) && !defined(CELLS_SCALAR)
    __m128i p;
    explicit Perm(const E& t){
        B v[16]{};copy(t.begin(),t.end(),v);
        p=_mm_loadu_si128((const __m128i*)v);
    }
    using Input=__m128i;
    static Input input(const E& r){
        B b[16]{};for(int j=0;j<12;j++)b[j]=r[j]*64;
        return _mm_loadu_si128((const __m128i*)b);
    }
    inline U apply(Input x)const{
        __m128i v=_mm_shuffle_epi8(x,p);
        U hi=_mm_movemask_epi8(v)&4095,lo=_mm_movemask_epi8(_mm_add_epi8(v,v))&4095;
        return rank24((hi<<12)|lo);
    }
#else
    E p;
    explicit Perm(E t):p(t){}
    using Input=E;
    static Input input(const E& r){return r;}
    U apply(Input x)const{return rank24(code(product(x,p)));}
#endif
};
void prep(){
    prepareIndex();
    for(int d=0;d<levels;d++){
        auto& v=weights[d];
        for(int c=0;c<11520;c++)for(int a=0;a<=11;a++)for(int b=0;b<=11&&a+b+d<=23;b++)
            v[c]+=U(H[0].hist[c][a])*H[1].total[b];
        sort(v.begin(),v.end());
        if(d<=min(maxd,7))ck(accumulate(v.begin(),v.end(),L(0))==raw[d],"convolution");
    }
    factors.resize(orbits.size());
    for(U g=0;g<orbits.size();g++){
        auto& st=orbits[g].stab;
        set<U> seen;
        auto& plan=factors[g];
        U n=0;
        for(auto& r:family.row){
            if(seen.count(family.classes[family.code(r)]))continue;
            U before=seen.size();
            for(auto s:st){
                E t=product(r,s);
                U id=family.classes[family.code(t)];
                ck(id!=0,"colour");
                seen.insert(id);
                ck(Perm(s).apply(Perm::input(r))==rank24(code(t)),"permutation control");
            }
            U size=seen.size()-before;
            ck(size&&st.size()%size==0&&12*size%st.size()==0,"row weight");
            U copies=12*size/st.size();
            n+=copies;
            plan.push_back({r,copies});
        }
        ck(seen.size()==960&&n*st.size()==11520,"Z quotient");
    }
}
// The sorted weights supply the least possible total for any k
// surviving keys out of count copies of the complete c distribution.
Wide floorWeight(int d,L count,L k){
    ck(k<=count*11520,"key count");
    Wide sum=0;
    for(U w:weights[d]){
        L take=min(k,count);
        sum+=Wide(w)*take;k-=take;
        if(!k)break;
    }
    return sum;
}
int checks=0;
void direct(const vector<Midpoint>& ms,const array<L,levels>& gained){
    // Uncompressed 60-site key calculation, using the original middles.
    Seen full;full.clear(ms.size()*11520);
    array<L,levels> observed{};
    for(const auto& m:ms){
        Key key{m.shape,m.original};
        for(int c=0;c<11520;c++){
            auto a=inverse(onA[c]),b=colors(prod(sol,H[0].core[c]),Bset);
            if(full.add(key.packed(a,b)))observed[m.d]++;
        }
    }
    ck(observed==gained,"original key expansion");checks++;
}
void process(vector<Midpoint>& ms,U g,U mult,bool control){
    auto& st=orbits[g].stab;
    stable_sort(ms.begin(),ms.end(),[](auto& a,auto& b){return a.d<b.d;});
    vector<Perm> list;list.reserve(ms.size()*st.size());
    size_t ends[levels]{};
    for(auto& m:ms){
        for(auto s:st)list.emplace_back(product(s,m.v));
        ends[m.d]+=st.size();
        baseKeys[m.d]+=mult;
    }
    actions+=ms.size()*mult;
    array<L,levels> gained{};
    for(const auto& z:factors[g]){
        auto x=Perm::input(z.row);
        ck(++stamp!=0,"timestamp wrap");
        size_t start=0;
        for(int d=0;d<=maxd;d++){
            size_t end=start+ends[d];
            L n=0;
            for(;start<end;start++){
                U& cell=mark[list[start].apply(x)];
                n+=cell!=stamp;cell=stamp;
            }
            gained[d]+=n*z.copies;
        }
        visits+=list.size();
    }
    for(int d=0;d<=maxd;d++)fresh[d]+=gained[d]*mult;
    if(control)direct(ms,gained);
    blocks++;
}
void countCells(bool allChecks){
    sort(all.begin(),all.end(),[](const auto& x,const auto& y){
        if(x.group!=y.group)return x.group<y.group;
        return x.v==y.v?x.d<y.d:x.v<y.v;
    });
    vector<Midpoint> ms;
    array<U,19> checked{};
    for(size_t start=0,end;start<all.size();start=end){
        end=start;ms.clear();
        while(end<all.size()&&all[end].group==all[start].group){
            if(end==start||all[end].v!=all[end-1].v)ms.push_back(all[end]);
            end++;
        }
        U g=all[start].group%256,h=orbits[g].stab.size();
        bool test=allChecks||(ms.size()>=3&&ms.size()<=128&&checked.at(h)<3);
        if(test)checked.at(h)++;
        process(ms,g,multiplier(all[start].group/256),test);
    }
    Wide sum=0;
    for(int d=0;d<=maxd;d++){
        Wide level=floorWeight(d,baseKeys[d],fresh[d]);
        sum+=level;
        cout<<"cell "<<d<<" "<<baseKeys[d]<<" "<<fresh[d]<<" "<<weights[d][0]<<" "
            <<weights[d].back()<<" "<<decimal(level)<<" "<<decimal(sum)<<endl;
    }
    cout<<"summary "<<blocks<<" "<<actions<<" "<<visits<<" "<<checks<<endl;
}
// Simultaneous rotations preserving the two face classes act on the
// middle by conjugation. Only expand transporters to the (already
// selected) edge representative, including every tie at that edge.
map<U,vector<U>> transport;
P inverseR[12];
bool sameAxis[16][16]{},leading[16][16]{};
void prepareRotations(){
    int turn[12][16];
    for(int g=0;g<12;g++){
        inverseR[g]=inv(rot[g]);
        for(int i=0;i<16;i++){
            P f=prod(prod(inverseR[g],mv[i]),rot[g]);
            turn[g][i]=find(mv,mv+16,f)-mv;
            ck(turn[g][i]<16,"conjugated move");
        }
    }
    for(int i=0;i<16;i++)for(int j=0;j<16;j++){
        sameAxis[i][j]=prod(mv[i],mv[j])==prod(mv[j],mv[i]);
        pair<int,int> p{i,j};
        leading[i][j]=!sameAxis[i][j];
        for(int g=0;g<12;g++)
            if(pair<int,int>{turn[g][i],turn[g][j]}<p)leading[i][j]=false;
    }
}
using Receiver=void(*)(P,int);
void transportMiddle(const P& p,int d,Receiver receive=mass::emit){
    U addr=address(edge(p));
    if(!addr)return;
    U e=addr/1024-1;
    auto [it,add]=transport.try_emplace(e);
    if(add){
        E key=representatives.at(e);
        for(U g=0;g<12;g++){
            E y;
            for(int j=0;j<12;j++)y[j]=inverseR[g][key[rot[g][j+24]-24]];
            U b=address(y);
            ck(b,"nonfree image");
            if(multiplier(b/1024-1))it->second.push_back(g);
        }
        ck(!it->second.empty(),"missing representative");
    }
    for(U g:it->second)receive(prod(prod(inverseR[g],p),rot[g]),d);
}
void generate(const P& p,int last,int d,Receiver receive=mass::emit){
    if(d==maxd)return;
    for(int m=0;m<16;m++){
        if(d==1&&!leading[last][m])continue;
        if(sameAxis[last][m]&&last%8>=m%8)continue;
        bool accept=!sameAxis[last][m]&&find(F[0].begin(),F[0].end(),m%8)!=F[0].end();
        if(d+1==maxd&&!accept)continue;
        auto q=prod(p,mv[m]);
        if(accept)transportMiddle(q,d+1,receive);
        generate(q,m,d+1,receive);
    }
}
void run(int depth,bool allChecks,bool fast){
    elapsed();setup();
    ck(depth>=2&&depth<=8,"depth");
    walk(id,-1,0,2);controls();
    fill_n(accepted,9,0);fill_n(skipped,9,0);buckets.clear();
    mass::reduce=true;maxd=min(depth,7);
    initialize();family.setup();
    maxd=depth;
    cerr<<"setup "<<elapsed()<<endl;
    if(fast){
        prepareRotations();emit(id,0);
        for(int i:F[1])for(int m:{i,i+8})generate(mv[m],m,1);
    }else dfs(id,-1,0);
    cerr<<"middles "<<all.size()<<" "<<elapsed()<<endl;
    prep();countCells(allChecks);
    cerr<<"done "<<elapsed()<<endl;
}
}
#ifndef GLOBAL_CHECKER_CELLS_LIBRARY
int main(int argc,char**argv)try{
    ck(argc>=2&&argc<=4,"depth [--all-checks] [--fast]");
    bool allChecks=false,fast=false;
    for(int i=2;i<argc;i++){
        if(string(argv[i])=="--all-checks")allChecks=true;
        else if(string(argv[i])=="--fast")fast=true;
        else ck(false,"unknown flag");
    }
    cells::run(stoi(argv[1]),allChecks,fast);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
