// Exact one-move union of a packed source ledger, after Python's orbit audit.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
#include <chrono>
#include <zlib.h>
using B=uint8_t;using U=uint32_t;using L=uint64_t;
constexpr U C=11520,P=369600,A=4608,ROW=C/4;
using Corner=std::array<B,24>;
struct Hash{size_t operator()(const Corner& a)const{
    uint64_t h=1469598103934665603ULL;
    for(B v:a){h^=v;h*=1099511628211ULL;}return h;
}};
struct Action{Corner pos,col;};
struct Route{U q,s,e,r,a;};
template<class T>std::vector<T> read(const std::string& p){
    std::ifstream f(p,std::ios::binary|std::ios::ate);if(!f)throw std::runtime_error("open "+p);
    auto n=f.tellg();if(n<0||size_t(n)%sizeof(T))throw std::runtime_error("size "+p);
    std::vector<T> out(size_t(n)/sizeof(T));f.seekg(0);f.read((char*)out.data(),n);
    if(!f)throw std::runtime_error("read "+p);return out;
}
struct Counts{L raw22=0,raw23=0,distinct22=0,distinct23=0,overlap22=0,overlap23=0;};
int main(int argc,char**argv)try{
    if(argc!=4&&argc!=5)throw std::runtime_error("directory source.ledger.gz output.json");
    auto start=std::chrono::steady_clock::now();std::string dir=argv[1];
    auto corners=read<Corner>(dir+"/corners.bin");auto acts=read<Action>(dir+"/actions.bin");
    auto routes=read<Route>(dir+"/routes.bin");
    if(corners.size()!=C||acts.size()!=A||routes.size()!=110592)throw std::runtime_error("dimensions");
    std::unordered_map<Corner,U,Hash> ci;ci.reserve(C*2);
    for(U i=0;i<C;i++)if(!ci.emplace(corners[i],i).second)throw std::runtime_error("corner duplicate");
    std::vector<uint16_t> maps(size_t(A)*C);
    for(U a=0;a<A;a++)for(U c=0;c<C;c++){
        Corner y;for(U j=0;j<24;j++)y[j]=acts[a].col[corners[c][acts[a].pos[j]]];
        auto it=ci.find(y);if(it==ci.end())throw std::runtime_error("corner action");
        maps[size_t(a)*C+c]=it->second;
    }
    for(auto r:routes)if(r.q>=P||r.s>=24||r.r>=P||r.a>=A)throw std::runtime_error("route");
    if(!std::is_sorted(routes.begin(),routes.end(),[](Route a,Route b){return a.q<b.q;}))
        throw std::runtime_error("route order");
    // The cap bounds memory and work even if source density is unexpectedly high.
    constexpr size_t CAP=160000000;
    std::vector<L> keys;keys.reserve(130000000);
    std::array<Counts,24> counts{};
    U ne;{std::ifstream f(dir+"/edges.bin",std::ios::binary|std::ios::ate);
        auto n=f.tellg();if(n<=0||n%12)throw std::runtime_error("edges");ne=U(n/12);}
    auto gz=gzopen(argv[2],"rb");if(!gz)throw std::runtime_error("ledger open");
    std::vector<B> buf(ROW*128);size_t ri=0;
    for(U q=0;q<P;){
        U n=std::min<U>(128,P-q),sz=n*ROW;
        if(gzread(gz,buf.data(),sz)!=int(sz))throw std::runtime_error("ledger read");
        for(U j=0;j<n;j++){
            const B* row=buf.data()+j*ROW;
            while(ri<routes.size()&&routes[ri].q==q+j){
                Route r=routes[ri++];auto& cnt=counts[r.s];auto map=maps.data()+size_t(r.a)*C;
                for(U c=0;c<C;c++){
                    U v=(row[c>>2]>>(2*(c&3)))&3;if(v<2)continue;
                    U tier=v==3?2:1;cnt.raw23++;cnt.raw22+=tier==2;
                    L key=(((L(r.s)*ne+r.e)*P+r.r)*C+map[c]);
                    if(keys.size()==CAP)throw std::runtime_error("160m candidate cap");
                    keys.push_back((key<<2)|tier);
                }
            }
        }
        q+=n;
    }
    B trailing;if(gzread(gz,&trailing,1)!=0||gzclose(gz)!=Z_OK||ri!=routes.size())
        throw std::runtime_error("ledger end");
    std::sort(keys.begin(),keys.end());
    // The independently replayed held-out samples must appear at their cost tier.
    auto held=read<L>(argc==5?argv[4]:dir+"/heldout.bin");
    for(L v:held){
        L key=v>>2,tier=v&3;
        auto it=std::lower_bound(keys.begin(),keys.end(),key<<2);
        bool ok=false;for(;it!=keys.end()&&(*it>>2)==key;++it)if((*it&3)>=tier)ok=true;
        if(!ok)throw std::runtime_error("held-out membership");
    }
    // Source-bucket overlaps can occur only at slice 0, edge id 0.
    std::vector<std::pair<L,U>> queries;
    for(size_t i=0;i<keys.size();){
        L k=keys[i]>>2;U v=0;
        do{v=std::max<U>(v,keys[i]&3);i++;}while(i<keys.size()&&(keys[i]>>2)==k);
        L x=k;U corner=x%C;x/=C;U q=x%P;x/=P;U edge=x%ne;x/=ne;U slice=x;
        if(slice>=24)throw std::runtime_error("key");
        auto& c=counts[slice];c.distinct23++;c.distinct22+=v>=2;
        if(slice==0&&edge==0)queries.emplace_back(L(q)*C+corner,v);
    }
    std::sort(queries.begin(),queries.end());
    if(!queries.empty()){
        gz=gzopen(argv[2],"rb");if(!gz)throw std::runtime_error("reopen");
        size_t k=0;
        for(U q=0;q<P;){
            U n=std::min<U>(128,P-q),sz=n*ROW;
            if(gzread(gz,buf.data(),sz)!=int(sz))throw std::runtime_error("reread");
            while(k<queries.size()&&queries[k].first<L(q+n)*C){
                auto [cell,tier]=queries[k++];U row=U(cell/C)-q,c=cell%C;
                U v=(buf[row*ROW+(c>>2)]>>(2*(c&3)))&3;
                counts[0].overlap23+=v>=1;counts[0].overlap22+=v>=2&&tier>=2;
            }
            q+=n;
        }
        if(k!=queries.size()||gzclose(gz)!=Z_OK)throw std::runtime_error("query close");
    }
    std::ofstream out(argv[3]);out<<"{\"raw_records\":"<<keys.size()
        <<",\"heldout_membership_checks\":"<<held.size()<<",\"source_overlap_queries\":"<<queries.size()<<",\"targets\":[";
    for(U i=0;i<24;i++){auto c=counts[i];
        out<<(i?",":"")<<"{\"slice\":"<<i<<",\"raw22\":"<<c.raw22<<",\"raw23\":"<<c.raw23
           <<",\"distinct22\":"<<c.distinct22<<",\"distinct23\":"<<c.distinct23
           <<",\"overlap_source22\":"<<c.overlap22<<",\"overlap_source23\":"<<c.overlap23
           <<",\"new22\":"<<c.distinct22-c.overlap22<<",\"new23\":"<<c.distinct23-c.overlap23<<"}";
    }
    out<<"],\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}\n";
    if(!out)throw std::runtime_error("output");
}catch(const std::exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
