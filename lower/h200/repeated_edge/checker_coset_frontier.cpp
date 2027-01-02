// Exact shallow labelled left-coset BFS. Input: moves, H core, H edge factors.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <stdexcept>
#include <algorithm>
using P=std::array<uint8_t,60>;
using C=std::array<uint8_t,24>;
using E=std::array<uint8_t,12>;
struct Hash {
    template<size_t N> size_t operator()(const std::array<uint8_t,N>& p) const {
        uint64_t h=1469598103934665603ULL;
        for(auto x:p){h^=x;h*=1099511628211ULL;}return h;
    }
};
P mul(const P&a,const P&b){P q;for(int i=0;i<60;i++)q[i]=a[b[i]];return q;}
P inv(const P&a){P q;for(int i=0;i<60;i++)q[a[i]]=i;return q;}
C corner(const P&p){C q;std::copy_n(p.begin(),24,q.begin());return q;}
E edge(const P&p){E q;std::copy_n(p.begin()+24,12,q.begin());return q;}
void need(bool x){if(!x)throw std::runtime_error("invalid group input");}
template<class T> void read(std::ifstream&f,T&x){need(bool(f.read((char*)&x,sizeof x)));}
int main(int argc,char**argv)try{
    need(argc==4);int depth=std::stoi(argv[2]);size_t cap=std::stoull(argv[3]);
    need(depth>=1&&depth<=9&&cap>0);
    std::ifstream f(argv[1],std::ios::binary);need(bool(f));
    std::array<P,16> moves;std::vector<P> core(11520),trit(81);
    for(auto&x:moves)read(f,x);for(auto&x:core)read(f,x);for(auto&x:trit)read(f,x);
    need(f.peek()==EOF);
    std::unordered_map<C,P,Hash> ci;
    for(auto&x:core)need(ci.emplace(corner(x),inv(x)).second);
    std::unordered_map<E,int,Hash> edgeCache;
    auto canonical=[&](P p){
        auto c=ci.find(corner(p));need(c!=ci.end());p=mul(p,c->second);
        E e=edge(p);auto it=edgeCache.find(e);int best;
        if(it==edgeCache.end()){
            E least;best=0;
            for(int i=0;i<81;i++){
                E z;for(int j=0;j<12;j++)z[j]=p[trit[i][24+j]];
                if(i==0||z<least){least=z;best=i;}
            }
            edgeCache.emplace(e,best);
        }else best=it->second;
        return mul(p,trit[best]);
    };
    P id;for(int i=0;i<60;i++)id[i]=i;
    id=canonical(id);
    std::unordered_set<P,Hash> seen;seen.insert(id);
    std::vector<P> front{id};std::vector<std::array<uint64_t,256>> hist;
    hist.push_back({});bool capped=false;int complete=0;
    for(int d=1;d<=depth;d++){
        // Collect every possible leftmost face on a shortest path to each
        // new coset. A canonical representative need not be a path itself.
        std::unordered_map<P,uint8_t,Hash> next;
        for(const auto&p:front){
            for(int m=0;m<16;m++){
                P q=canonical(mul(moves[m],p));
                if(seen.find(q)!=seen.end())continue;
                auto it=next.find(q);
                if(it!=next.end()){it->second|=uint8_t(1u<<(m%8));continue;}
                if(seen.size()+next.size()>=cap){capped=true;break;}
                next.emplace(q,uint8_t(1u<<(m%8)));
            }
            if(capped)break;
        }
        if(capped)break;
        std::array<uint64_t,256> counts{};front.clear();front.reserve(next.size());
        for(auto& [q,mask]:next){counts[mask]++;seen.insert(q);front.push_back(q);}
        hist.push_back(counts);complete=d;
    }
    std::cout<<"{\"complete_depth\":"<<complete<<",\"capped\":"<<(capped?"true":"false")
             <<",\"edge_cache\":"<<edgeCache.size()<<",\"inward_mask_histogram\":[";
    for(size_t i=0;i<hist.size();i++){
        if(i)std::cout<<",";std::cout<<"{";
        bool first=true;
        for(int j=1;j<256;j++)if(hist[i][j]){
            if(!first)std::cout<<",";first=false;
            std::cout<<"\""<<j<<"\":"<<hist[i][j];
        }
        std::cout<<"}";
    }
    std::cout<<"]}\n";
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
