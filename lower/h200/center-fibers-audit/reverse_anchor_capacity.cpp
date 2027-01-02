// Costed orbit bound for B-middle-A, using a projected-word dynamic program.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <algorithm>
#include <string>
using U=unsigned __int128;
using Code=uint32_t;
using P=std::array<int,12>;
struct Trans {
    Code tab[4][64]{};
    explicit Trans(P p) {
        P inv{};for(int i=0;i<12;++i)inv[p[i]]=i;
        for(int c=0;c<4;++c)for(int v=0;v<64;++v)
          for(int j=0;j<3;++j)tab[c][v]|=Code((v>>(2*j))&3)<<(2*inv[3*c+j]);
    }
    Code operator()(Code x)const {
        return tab[0][x&63]|tab[1][(x>>6)&63]|tab[2][(x>>12)&63]|tab[3][x>>18];
    }
};
P readp() {
    P p;int mask=0;for(int &i:p){std::cin>>i;assert(i>=0&&i<12);mask|=1<<i;}
    assert(mask==4095);return p;
}
std::string dec(U x){
    if(!x)return "0";std::string s;
    while(x){s+=char('0'+x%10);x/=10;}std::reverse(s.begin(),s.end());return s;
}
int main(){
    int maxd;std::cin>>maxd;assert(maxd>=0&&maxd<=8);
    std::vector<P> moves,gens,trits;
    for(int i=0;i<16;++i)moves.push_back(readp());
    int ng;std::cin>>ng;assert(ng==8);
    for(int i=0;i<ng;++i)gens.push_back(readp());
    for(int i=0;i<81;++i)trits.push_back(readp());
    bool allow[16][16];for(auto &row:allow)for(bool &v:row){int x;std::cin>>x;v=x;}
    int nr;std::cin>>nr;assert(nr==24);
    std::vector<Code> targets(nr);for(auto &x:targets)std::cin>>x;
    std::vector<int> index(1<<24,-1),codes;
    for(Code x=0;x<(1u<<24);++x){
        int n[4]{};for(int i=0;i<12;++i)++n[(x>>(2*i))&3];
        if(n[0]==3&&n[1]==3&&n[2]==3&&n[3]==3){
            index[x]=codes.size();codes.push_back(x);
        }
    }
    int N=codes.size();assert(N==369600);
    std::vector<std::array<int,16>> next(N);
    std::vector<Trans> mt,bt,gt;
    for(auto p:moves)mt.emplace_back(p);
    for(auto p:trits)bt.emplace_back(p);
    for(auto p:gens)gt.emplace_back(p);
    for(int i=0;i<N;++i)for(int m=0;m<16;++m){
        next[i][m]=index[mt[m](codes[i])];assert(next[i][m]>=0);
    }
    std::vector<int> orb(N,-1),sizes;
    for(int i=0;i<N;++i)if(orb[i]<0){
        int o=sizes.size();std::vector<int> q{i};orb[i]=o;
        for(size_t j=0;j<q.size();++j)for(auto &g:gt){
            int v=index[g(codes[q[j]])];assert(v>=0);
            if(orb[v]<0){orb[v]=o;q.push_back(v);}else assert(orb[v]==o);
        }
        assert(11520%q.size()==0);sizes.push_back(q.size());
    }
    int no=sizes.size();
    std::vector<int> targetOrbit(nr);
    for(int r=0;r<nr;++r){int i=index[targets[r]];assert(i>=0);targetOrbit[r]=orb[i];}
    // Keep the anchor census compressed by cost and selected palette.
    struct Anchor{int cost;Code code;uint64_t count;};
    int na;std::cin>>na;std::vector<Anchor> anchors(na);
    for(auto &a:anchors){std::cin>>a.cost>>a.code>>a.count;assert(a.cost>=0&&a.cost<=4&&index[a.code]>=0);}
    int cap[81][24];for(auto &row:cap)for(int &v:row){std::cin>>v;assert(v>=0);}
    assert(std::cin);
    // W stores charged starts after the B trit. A fixed middle depth
    // determines the remaining budget for the two checkerboard ends.
    auto wi=[&](int b,int d,int c,int z){return (((b*(maxd+1)+d)*5+c)*N+z);};
    std::vector<uint64_t> W(2*(maxd+1)*5*N);
    for(auto a:anchors)for(int t=0;t<81;++t){
        int y=index[bt[t](a.code)];assert(y>=0);
        for(int b=0;b<2;++b)for(int d=0;d<=maxd;++d){
            int budget=(b?23:21)-a.cost-d;
            if(budget>=0)W[wi(b,d,a.cost,y)]+=a.count*cap[t][budget];
        }
    }
    std::vector<std::vector<int>> forbidden(16);
    for(int last=0;last<16;++last)for(int m=0;m<16;++m)
        if(!allow[last][m])forbidden[last].push_back(m);
    // One DP per distinct target orbit. G_d(last,z) counts allowed
    // length-d continuations ending in that orbit.
    std::vector<std::vector<std::vector<std::vector<U>>>> result(
        no,std::vector<std::vector<std::vector<U>>>(2,
        std::vector<std::vector<U>>(maxd+1,std::vector<U>(5))));
    std::vector<uint64_t> cur(16*N),following(16*N),none(N);
    std::vector<bool> used(no);
    for(int o:targetOrbit)used[o]=true;
    for(int o=0;o<no;++o)if(used[o]){
        for(int m=0;m<16;++m)for(int z=0;z<N;++z)cur[m*N+z]=(orb[z]==o);
        for(int z=0;z<N;++z)none[z]=(orb[z]==o);
        for(int d=0;d<=maxd;++d){
            if(d){
                for(int z=0;z<N;++z){
                    uint64_t v[16],sum=0;
                    for(int m=0;m<16;++m)sum+=(v[m]=cur[m*N+next[z][m]]);
                    none[z]=sum;
                    if(d<maxd)for(int last=0;last<16;++last){
                        uint64_t n=sum;for(int m:forbidden[last])n-=v[m];
                        following[last*N+z]=n;
                    }
                }
                if(d<maxd)cur.swap(following);
            }
            for(int b=0;b<2;++b)for(int c=0;c<=4;++c){
                U sum=0;
                for(int z=0;z<N;++z)sum+=U(none[z])*W[wi(b,d,c,z)];
                result[o][b][d][c]=sum;
            }
        }
    }
    std::cout<<"orbits "<<no<<"\n";
    for(int r=0;r<nr;++r)for(int b=0;b<2;++b)for(int radius=0;radius<=4;++radius){
        int o=targetOrbit[r],stab=11520/sizes[o];
        for(int d=0;d<=maxd;++d){
            U total=0;
            for(int c=0;c<=radius;++c)total+=result[o][b][d][c]*stab;
            std::cout<<r<<" "<<(b?23:21)<<" "<<radius<<" "<<d<<" "<<dec(total)<<"\n";
        }
    }
}
