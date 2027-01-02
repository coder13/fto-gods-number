// Orbit-filtered upper bound for A-middle-B with short anchors.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using U = unsigned __int128;
using P = std::array<int,12>;
using Code = uint32_t;
struct Transform {
    Code t[4][64]{};
    explicit Transform(const P &p) {
        P inv{};
        for (int i=0;i<12;++i) inv[p[i]]=i;
        for (int c=0;c<4;++c) for (int v=0;v<64;++v)
            for (int j=0;j<3;++j)
                t[c][v] |= Code((v>>(2*j))&3) << (2*inv[3*c+j]);
    }
    Code apply(Code x) const {
        return t[0][x&63] | t[1][(x>>6)&63] | t[2][(x>>12)&63] | t[3][x>>18];
    }
};
Code readcode() { Code c; std::cin>>c; assert(c<(1u<<24)); return c; }
P readperm() {
    P p; int mask=0;
    for (int &i:p) {std::cin>>i; assert(i>=0 && i<12); mask |= 1<<i;}
    assert(mask==4095); return p;
}
std::string decimal(U x) {
    if (!x) return "0";
    std::string s;
    while(x) {s += char('0'+x%10); x/=10;}
    std::reverse(s.begin(),s.end()); return s;
}
int main() {
    int maxdepth;std::cin>>maxdepth;assert(maxdepth>=0 && maxdepth<=6);
    std::vector<P> gens, turns, trits;
    for(int i=0;i<8;++i) gens.push_back(readperm());
    for(int i=0;i<16;++i) turns.push_back(readperm());
    for(int i=0;i<81;++i) trits.push_back(readperm());
    bool allow[16][16];
    for(auto &row:allow) for(bool &v:row) {int x;std::cin>>x;v=x;}
    int nr; std::cin>>nr; assert(nr==24);
    std::vector<Code> targets(nr);
    for(auto &x:targets) x=readcode();
    // All balanced four-colour palettes. BFS under the eight A turns
    // partitions them into left-core orbits.
    std::vector<int> orbit(1<<24,-1), sizes;
    std::vector<Transform> gt;
    for(auto p:gens) gt.emplace_back(p);
    for(Code x=0;x<(1u<<24);++x) {
        if(orbit[x]>=0) continue;
        int count[4]{};
        for(int i=0;i<12;++i) ++count[(x>>(2*i))&3];
        if(count[0]!=3 || count[1]!=3 || count[2]!=3 || count[3]!=3) continue;
        int id=sizes.size();
        std::vector<Code> q{x}; orbit[x]=id;
        for(size_t i=0;i<q.size();++i) for(const auto &g:gt) {
            Code y=g.apply(q[i]);
            if(orbit[y]<0) {orbit[y]=id;q.push_back(y);}
            else assert(orbit[y]==id);
        }
        assert(11520%q.size()==0);
        sizes.push_back(q.size());
    }
    int no=sizes.size();
    // Weight is anchor multiplicity times the palette stabilizer.
    std::vector<std::vector<uint64_t>> weight(5,std::vector<uint64_t>(no));
    uint64_t hist[5][11521]{};
    int na;std::cin>>na;
    for(int i=0;i<na;++i) {
        int cost;std::cin>>cost; Code x=readcode();uint64_t n;std::cin>>n;
        int o=orbit[x];assert(cost>=0 && cost<=4 && o>=0);
        weight[cost][o] += n*(11520/sizes[o]);
        hist[cost][11520/sizes[o]] += n;
    }
    int cap[81][24];
    for(auto &row:cap) for(int &v:row) {std::cin>>v;assert(v>=0);}
    assert(std::cin);
    // For each target and right trit, undo the trit before the middle.
    std::vector<std::array<Code,81>> desired(nr);
    for(int t=0;t<81;++t) {
        Transform tr(trits[t]);
        for(int r=0;r<nr;++r) desired[r][t]=tr.apply(targets[r]);
    }
    std::array<P,16> inv{};
    for(int m=0;m<16;++m) for(int i=0;i<12;++i) inv[m][turns[m][i]]=i;
    // Count words by the orbit required at their left endpoint.
    std::vector<uint32_t> hits(nr*(maxdepth+1)*81*no);
    auto offset=[&](int r,int d,int t,int o){return (((r*(maxdepth+1)+d)*81+t)*no+o);};
    auto visit=[&](auto &&self,const P &ui,int d,int last)->void {
        Transform middle(ui);
        for(int r=0;r<nr;++r) for(int t=0;t<81;++t) {
            Code x=middle.apply(desired[r][t]);
            int o=orbit[x];assert(o>=0);
            ++hits[offset(r,d,t,o)];
        }
        if(d==maxdepth)return;
        for(int m=0;m<16;++m) if(last<0 || allow[last][m]) {
            P next;
            // Inverse of p * move is inverse(move) * inverse(p).
            for(int i=0;i<12;++i) next[i]=inv[m][ui[i]];
            self(self,next,d+1,m);
        }
    };
    P id;for(int i=0;i<12;++i)id[i]=i;
    visit(visit,id,0,-1);
    std::cout<<"orbits "<<no<<"\n";
    for(int c=0;c<5;++c) for(int k=1;k<=11520;++k)
        if(hist[c][k]) std::cout<<"hist "<<c<<" "<<k<<" "<<hist[c][k]<<"\n";
    for(int r=0;r<nr;++r) for(int d=0;d<=maxdepth;++d) for(int t=0;t<81;++t) {
        uint64_t n=0;
        for(int o=0;o<no;++o) n+=hits[offset(r,d,t,o)];
        std::cout<<"words "<<r<<" "<<d<<" "<<t<<" "<<n<<"\n";
    }
    for(int r=0;r<nr;++r) for(int radius=0;radius<=4;++radius)
      for(int total:{21,23}) {
        U sum=0;
        for(int d=0;d<=maxdepth;++d) {
            for(int t=0;t<81;++t) for(int o=0;o<no;++o) {
                uint32_t h=hits[offset(r,d,t,o)];
                if(!h)continue;
                for(int c=0;c<=radius;++c)
                    if(total-c-d>=0)
                        sum += U(h)*weight[c][o]*cap[t][total-c-d];
            }
            std::cout<<r<<" "<<radius<<" "<<total<<" "<<d<<" "<<decimal(sum)<<"\n";
        }
      }
}
