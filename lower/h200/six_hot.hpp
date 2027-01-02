#pragma once
// Include after six_shared.cpp. Single-thread filter scratch belongs to
// one destination edge. Require trivial stabilizer or fall back to norm().
namespace sixhot {
using A=sixgraph::Link;
struct Plan {
    twist_fast::Shuffle t;
    template<size_t N> void build(const std::array<A,N>& path){
        State p=moves[16],c=moves[16];
        for(auto a:path){
            unsigned h=a.g/G,g=a.g%G;
            State lift{},q=p;
            for(int j=36;j<60;j++)lift[solved[j]]=shared::images[h][j];
            for(int j=36;j<60;j++)p[j]=q[moves[a.m][pos[g][j]]];
            for(int j=36;j<44;j++)c[j]=col[g][lift[c[j]]];
        }
        twist_fast::Mapping map;
        map.build(moves[16],p,c);
        t.build(map);
    }
};
template<size_t N> inline S pose(L x,const std::array<A,N>& path){
    S c=x>>48;
    for(auto a:path)c=symCorner[a.g%G][shared::corner[a.g/G][moveCorner[a.m][c]]];
    return c;
}
// Two disjoint 24-bit slices of the mixed center hash.
inline U mid(L x){return (x>>12)&0xffffff;}
inline U ends(L x){return (x&4095)|((x>>24)&0xfff000);}
// Mix all six packed bytes so the fixed color multiplicities do not
// concentrate the filter on a fraction of the available indices.
struct Filter {
    static inline L mix(L x){return ((x&MASK)*0x9e3779b97f4a7c15ULL)>>16;}
    std::vector<L> a,b;
    void reset(){a.assign(1<<18,0);b.assign(1<<18,0);}
    void add(L x){
        x=mix(x);auto i=mid(x),j=ends(x);
        a[i>>6]|=L(1)<<(i&63);
        b[j>>6]|=L(1)<<(j&63);
    }
    bool maybe(L x)const{
        x=mix(x);auto i=mid(x),j=ends(x);
        return ((a[i>>6]>>(i&63))&(b[j>>6]>>(j&63))&1)!=0;
    }
};
}
