// Exact template layers. Reuse the global_template.cpp coordinate system.
// All levels are per canonical edge, with the least rank pair at ties.
#define GLOBAL_TEMPLATE_LIBRARY
#include "global_template.cpp"
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <cstring>
namespace frontier {
static constexpr U range=P*P;
static constexpr L expected[]={1,1,6,56,726,9302,118744,1512165,19267090,244512231,3081812993ULL};
void init(){
    threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(U g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);check(f.peek()==EOF,"model tail");
    prepare();buildGraph();
}
struct LayerIndex{
    vector<U> offsets;
    vector<U> values;
    void load(ifstream& f,int d){
        offsets.resize(N+1);
        values.resize(expected[d]);
        U k=0;
        for(U i=0;i<N;i++){
            offsets[i]=k;
            U n;read(f,n);
            check(n<=range && L(k)+n<=values.size(),"layer bucket length");
            if(n){
                f.read((char*)&values[k],4*n);
                check(f.good()&&values[k+n-1]<range,"layer entry");
                for(U j=k+1;j<k+n;j++)check(values[j-1]<values[j],"layer order");
            }
            k+=n;
        }
        check(k==expected[d],"layer size");
        offsets[N]=k;
    }
    bool has(U e,U x)const{
        return binary_search(values.begin()+offsets[e],values.begin()+offsets[e+1],x);
    }
};
struct Input {
    LayerIndex layers[10];
    Input(){
        ifstream f("templates",ios::binary);
        for(int i=1;i<=9;i++)layers[i].load(f,i);
        check(f.peek()==EOF,"layer tail");
        auto [e,x]=query(solved);
        auto& a=layers[0];a.values.push_back(x);
        a.offsets.assign(N+1,1);fill_n(a.offsets.begin(),e+1,0);
    }
    template<class Fn> void each(int d,U e,const Fn& fn)const{
        auto& a=layers[d];
        for(U i=a.offsets[e];i<a.offsets[e+1];i++)fn(a.values[i]);
    }
};
// The full layer 10 is accessed read-only by bucket, without heap copies.
struct Ten {
    int fd;
    const U* values;
    const U* offsets;
    size_t bytes;
    Ten(){
        fd=open("shell10",O_RDONLY);
        struct stat info{};
        bytes=4*(expected[10]+N+1);
        check(fd>=0 && fstat(fd,&info)==0 && L(info.st_size)==bytes,"layer ten size");
        offsets=(const U*)mmap(nullptr,bytes,PROT_READ,MAP_SHARED,fd,0);
        check(offsets!=MAP_FAILED,"map shell10");
        values=offsets+N+1;
        check(offsets[0]==0&&offsets[N]==expected[10],"offset range");
        for(U i=0;i<N;i++)check(offsets[i]<=offsets[i+1],"offset order");
    }
    ~Ten(){munmap((void*)offsets,bytes);close(fd);}
    template<class Fn> void each(U e,const Fn& fn)const{
        for(U i=offsets[e];i<offsets[e+1];i++)fn(values[i]);
    }
};
// Avoid zeroing P² bits per bucket. The list remembers all touched
// positions, including old layers excluded from the new frontier.
struct Seen {
    vector<L> bits=vector<L>((range+63)/64);
    vector<U> touched;
    vector<U> codes;
    bool insert(U v){
        L& q=bits[v>>6];
        L bit=L(1)<<(v&63);
        if(q&bit)return false;
        if(!q)codes.push_back(v>>6);
        q|=bit;touched.push_back(v);return true;
    }
    void clear(){
        for(U y:codes)bits[y]=0;
        codes.clear();
        touched.clear();
    }
};
inline U transportKey(U e,const Shuffle& t,U x){
    U v=t.apply(x);
    return orderH[e]==1?v:normKey(e,v);
}
// Expand exactly one destination. Every neighbour of shell ten is
// at distance 9, 10 or 11. Earlier layers can be inserted up front.
template<class F>
void expand(const Input& in,const Ten& ten,U e,Seen& seen,const F& visit){
    for(auto a:incoming[e]){
        auto& t=*sh[a.m][a.g];
        ten.each(a.from,[&](U x){
            U v=transportKey(e,t,x);
            if(seen.insert(v))visit(v);
        });
    }
}
void base(const Input& in,const Ten& ten,U e,Seen& seen){
    seen.clear();
    auto insert=[&](U x){check(x<range && seen.insert(x),"bad input key");};
    for(int d=0;d<=9;d++)in.each(d,e,insert);
    ten.each(e,insert);
}
// 64 quotient delimiters per group, plus one unary bit and R low
// bits per distinct code. Each edge has a sentinel and a guard word.
template<U R,U Drop=6> struct Layout{
    static constexpr U groups=1+((range-1)>>(Drop+R+6));
    static constexpr L bytes(L count){
        return 8 + 4*(groups+1) + 8*(groups+1+(count*(R+1)+63)/64);
    }
};
}
