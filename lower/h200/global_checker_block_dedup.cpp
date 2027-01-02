// Exact deduplication of B blocks modulo free frames and B-preserving
// puzzle symmetries. The Python driver exports independently checked actions.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <unordered_map>
#include <vector>

using Byte = uint8_t;
using Site = std::array<Byte,60>;
using Corner = std::array<Byte,24>;
using Edge = std::array<Byte,12>;
template<class T> struct Hash {
    size_t operator()(const T& a) const {
        uint64_t h=1469598103934665603ULL;
        for(auto x:a) { h^=x; h*=1099511628211ULL; }
        return h;
    }
};
void check(bool x) { if(!x) throw std::runtime_error("invalid input or invariant"); }
template<class T> std::vector<T> read(const std::string& p,size_t n) {
    std::vector<T> out(n);
    std::ifstream f(p,std::ios::binary);
    check(bool(f.read(reinterpret_cast<char*>(out.data()),n*sizeof(T))));
    check(f.peek()==EOF);
    return out;
}
Corner corner(const Site& s) {
    Corner c; std::copy_n(s.begin(),24,c.begin()); return c;
}
Edge edge(const Site& s) {
    Edge e; std::copy_n(s.begin()+24,12,e.begin()); return e;
}
Corner inverse(const Corner& c) {
    Corner r; for(int i=0;i<24;i++) r[c[i]]=i; return r;
}
struct Record {
    uint64_t edge;
    uint32_t tag;
    bool operator<(const Record& x) const {
        return edge<x.edge || (edge==x.edge && tag<x.tag);
    }
};
uint64_t edgeKey(const Site& x) {
    uint64_t k=0;
    for(int j=0;j<12;j++) { check(x[24+j]>=24 && x[24+j]<36); k|=uint64_t(x[24+j]-24)<<(4*j); }
    return k;
}
struct DSU {
    std::vector<int> p;
    explicit DSU(int n):p(n) { std::iota(p.begin(),p.end(),0); }
    int root(int x) { while(p[x]!=x) { p[x]=p[p[x]]; x=p[x]; } return x; }
    bool join(int a,int b) { a=root(a); b=root(b); if(a==b) return false; p[a]=b; return true; }
    int size() { int n=0; for(int i=0;i<int(p.size());i++) n+=root(i)==i; return n; }
};
int main(int argc,char** argv) try {
    check(argc==3);
    std::string d=argv[1]; int n=std::stoi(argv[2]); check(n>0 && n<=100000);
    auto x=read<Site>(d+"/states",n);
    auto g=read<Site>(d+"/group",933120);
    auto rot=read<Site>(d+"/rot",12);
    auto sym=read<Site>(d+"/sym",576); // pairs of site and colour permutations
    auto solved=read<Site>(d+"/solved",1)[0];
    std::unordered_map<Corner,int,Hash<Corner>> ci, colour;
    std::unordered_map<Edge,int,Hash<Edge>> ei;
    std::vector<Corner> cp, ciInv;
    std::vector<int> gix(11520*81,-1);
    for(int k=0;k<int(g.size());k++) {
        Corner c=corner(g[k]); Edge e=edge(g[k]);
        auto cr=ci.emplace(c,int(ci.size()));
        if(cr.second) {
            cp.push_back(c); ciInv.push_back(inverse(c));
            Corner col; for(int j=0;j<24;j++) col[j]=solved[c[j]];
            check(colour.emplace(col,cr.first->second).second);
        }
        int cidx=cr.first->second, eidx=ei.emplace(e,int(ei.size())).first->second;
        check(cidx<11520 && eidx<81);
        int& slot=gix[cidx*81+eidx]; check(slot==-1); slot=k;
    }
    check(ci.size()==11520 && ei.size()==81 &&
          std::all_of(gix.begin(),gix.end(),[](int i){return i>=0;}));
    std::vector<int> xci(n);
    for(int i=0;i<n;i++) {
        auto it=colour.find(corner(x[i])); check(it!=colour.end()); xci[i]=it->second;
    }
    std::array<int,81> representative; representative.fill(-1);
    for(int c=0;c<11520;c++)for(int e=0;e<81;e++) representative[e]=gix[c*81+e];
    // The 972 edge actions identify (B edge action, rotation) uniquely.
    std::array<std::array<int,12>,972> ep;
    for(int e=0;e<81;e++)for(int r=0;r<12;r++)
        for(int j=0;j<12;j++) ep[e*12+r][j]=g[representative[e]][rot[r][24+j]];
    std::vector<Record> records; records.reserve(uint64_t(n)*972);
    for(int i=0;i<n;i++)for(int er=0;er<972;er++) {
        uint64_t key=0;
        for(int j=0;j<12;j++) { int v=x[i][ep[er][j]]-24; check(v>=0&&v<12); key|=uint64_t(v)<<(4*j); }
        records.push_back({key,uint32_t(i*972+er)});
    }
    std::sort(records.begin(),records.end());
    DSU native(n), all(n);
    uint64_t matches=0;
    std::ofstream witnesses(d+"/witnesses"); check(bool(witnesses));
    for(int j=0;j<n;j++)for(int k=0;k<288;k++) {
        const auto& p=sym[2*k]; const auto& c=sym[2*k+1];
        Site y; for(int z=0;z<60;z++) y[z]=c[x[j][p[z]]];
        uint64_t key=edgeKey(y);
        auto it=std::lower_bound(records.begin(),records.end(),Record{key,0});
        for(;it!=records.end()&&it->edge==key;++it) {
            int i=it->tag/972, er=it->tag%972, e=er/12, r=er%12;
            Corner invr=inverse(corner(rot[r])), wanted;
            // Undo the rotation on the target corner colours.
            for(int z=0;z<24;z++) wanted[z]=y[invr[z]];
            auto q=colour.find(wanted); if(q==colour.end()) continue;
            Corner bc;
            for(int z=0;z<24;z++) bc[z]=ciInv[xci[i]][cp[q->second][z]];
            auto bci=ci.find(bc); if(bci==ci.end()) continue;
            int gi=gix[bci->second*81+e];
            const auto& b=g[gi];
            bool equal=true;
            for(int z=0;z<60&&equal;z++) equal=x[i][b[rot[r][z]]]==y[z];
            if(equal) {
                ++matches;
                if(all.join(i,j)) witnesses<<i<<" "<<j<<" "<<k<<" "<<gi<<" "<<r<<"\n";
                if(k==0) native.join(i,j); // first symmetry is identity
            }
        }
    }
    std::cout<<"{\"blocks\":"<<n<<",\"native_frame_classes\":"<<native.size()
             <<",\"preserving_symmetry_classes\":"<<all.size()
             <<",\"matching_transports\":"<<matches<<"}\n";
} catch(const std::exception& e) { std::cerr<<e.what()<<"\n"; return 1; }
