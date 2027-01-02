// Independent direct-digit audit of the two-move center-neighbor census.
// Unlike the producer, this uses no bit-sliced action lookup tables.
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using B=uint8_t;using U=uint32_t;using L=uint64_t;
using Digits=array<B,24>;
struct Action{B src;array<B,24> perm;array<B,8> col;};
vector<B> read(const char* path){
    ifstream f(path,ios::binary|ios::ate);auto n=f.tellg();
    if(n<0)throw runtime_error("open");
    vector<B>v(static_cast<size_t>(n));f.seekg(0);f.read((char*)v.data(),n);
    if(!f)throw runtime_error("read");return v;
}
U u32(const B*p){return U(p[0])|U(p[1])<<8|U(p[2])<<16|U(p[3])<<24;}
L u64(const B*p){return L(u32(p))|L(u32(p+4))<<32;}
vector<Action> actions(const vector<B>&v){
    if(v.size()%33)throw runtime_error("actions");
    vector<Action>a;
    for(size_t i=0;i<v.size();i+=33){
        Action x{};x.src=v[i];if(x.src>1)throw runtime_error("side");
        for(int s=0;s<2;s++){
            for(int j=0;j<12;j++){
                B p=v[i+1+16*s+j];if(p>=12)throw runtime_error("site");
                x.perm[12*s+j]=p;
            }
            for(int j=0;j<4;j++){
                B c=v[i+13+16*s+j];if(c>=4)throw runtime_error("color");
                x.col[4*s+j]=c;
            }
        }
        a.push_back(x);
    }
    return a;
}
Digits transform_digits(const Action&a,const Digits&x){
    Digits y;
    for(int s=0;s<2;s++){
        int src=s?1-a.src:a.src;
        for(int j=0;j<12;j++)
            y[12*s+j]=a.col[4*s+x[12*src+a.perm[12*s+j]]];
    }
    return y;
}
U encode(const Digits&x,int side){
    U v=0;for(int j=0;j<12;j++)v|=U(x[12*side+j])<<(2*j);return v;
}
int main(int argc,char**argv)try{
    if(argc!=6)throw runtime_error("codes group moves targets neighbors");
    auto start=chrono::steady_clock::now();
    auto cb=read(argv[1]),gb=read(argv[2]),mb=read(argv[3]),tb=read(argv[4]),nb=read(argv[5]);
    auto group=actions(gb),moves=actions(mb);
    constexpr U P=369600;
    U width=moves.size();
    if(cb.size()!=4*P||group.size()!=576||(width!=225&&width!=2913)||
       tb.size()!=864*8||nb.size()!=size_t(864)*width*10)throw runtime_error("dimensions");
    vector<U>rank(1<<24,UINT32_MAX),codes(P);
    for(U i=0;i<P;i++){codes[i]=u32(&cb[4*i]);rank[codes[i]]=i;}
    auto decode=[&](U a,U b){
        Digits x;
        for(int j=0;j<12;j++){
            x[j]=(codes.at(a)>>(2*j))&3;x[12+j]=(codes.at(b)>>(2*j))&3;
        }return x;
    };
    auto key=[&](const Digits&x){
        U a=rank[encode(x,0)],b=rank[encode(x,1)];
        if(a>=P||b>=P)throw runtime_error("rank");return (L(a)<<19)|b;
    };
    U checked=0;
    for(U t=0;t<864;t++){
        Digits x=decode(u32(&tb[8*t]),u32(&tb[8*t+4]));
        for(U m=0;m<width;m++){
            const B* rec=&nb[10*(t*width+m)];L want=u64(rec);
            U gi=U(rec[8])|(U(rec[9])<<8);if(gi>=576)throw runtime_error("group id");
            Digits y=transform_digits(moves[m],x);
            if(key(transform_digits(group[gi],y))!=want)throw runtime_error("witness");
            for(const auto&g:group)if(key(transform_digits(g,y))<want)throw runtime_error("not minimum");
            checked++;
        }
    }
    cout<<"{\"direct_digit_routes_checked\":"<<checked
        <<",\"group_images_per_route\":"<<group.size()
        <<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}catch(const exception&e){cerr<<e.what()<<"\n";return 1;}
