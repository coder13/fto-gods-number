#pragma once
// Optional pruning for the half-graph sampler.
// A path is in FORWARD order. The sampler enumerates its links backwards.
#include "six_half.hpp"
namespace halfprune {
using sixhalf::Link; using sixhalf::Graph; using sixhalf::G; using sixhalf::B; using sixhalf::S;
constexpr B opposite[8]={7,6,3,2,5,4,1,0};
inline B transported(const Graph& graph,S g,B m){
    return graph.undoMove[g%G][m]&7;
}
// Report the status of a followed by b. The frame between them is
// determined by a.g. Insert no unrecorded tie action in the stream.
enum Status : B { reject, separate, pair };
inline Status boundary(const Graph& graph,Link a,Link b){
    B old=transported(graph,a.g,a.m),next=b.m&7;
    if(next==old)return reject;
    if(next!=opposite[old])return separate;
    B first=a.m&7;
    return first<opposite[first]?pair:reject;
}
// For a shell row produced by link a, choose any tie g actually giving
// the final minimum. g=0 for no further action. Only the face matters.
inline B inward(const Graph& graph,Link a,S g){
    return transported(graph,g,graph.undoMove[a.g%G][a.m]);
}
// Return 0xff for an invalid path. Otherwise return the mask of
// disallowed inward faces. Evaluate ONCE per composed transform.
template<size_t n> inline B forbidden(const Graph& graph,const std::array<Link,n>& path){
    static_assert(n>=1);
    B first=path[0].m&7;
    B mask=B(1u<<first);
    bool paired=false;
    for(size_t j=1;j<n;j++){
        Status b=boundary(graph,path[j-1],path[j]);
        if(b==reject||(b==pair&&paired))return 255;
        paired=(b==pair);
        if(j==1&&paired)mask|=B(1u<<opposite[first]);
    }
    return mask;
}
}
