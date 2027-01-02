#pragma once
// Include after six_axis_joint.hpp. Call inwardcut::prepare() once after
// axisjoin::prepare(). Skip only [lo,hi) from excluded(shell,r) on BOTH
// sides. Restrict this optimization to searches preserving shortest paths.
//
// View the route FROM the midpoint, including its final edge tie. Each
// recorded face admits a turn from this row to the preceding shell. If
// that face also occurs in the last streamed run, commute the two copies
// together and shorten. If the last run is a singleton and its opposite
// is inward, order this pair low-first in the frame BEFORE the streamed
// turn. Swapping a high-first pair leaves a legal cut at the same depth:
// the intermediate vertex on a shortest path has exact shell distance.
// All earlier frames stay fixed. Canonicalization can change only after
// the replaced arc and all terminal ties must still be enumerated.
// The swapped low turn cannot itself cause an opposite-order rejection.
// The preceding axis is distinct, so the off-axis rule is preserved.
//
// An inward mask is conservative: any subset suffices. For a shared center
// take the intersection over every full payload in BOTH shells. Picking
// one arbitrary inward face for a shared center would be unsound.
namespace axisjoin::inwardcut {
using Cuts = std::array<U,13>;
inline std::vector<Cuts> bounds;
inline const Layer* active=nullptr;
// Buckets [low,both,high] for each axis, followed by an unknown bucket.
// Prefer a known pair if there are several possible inward axes.
inline B classify(B mask){
    for(B i=0;i<4;i++){
        B a=faces[i],b=halfprune::opposite[a];
        if((mask>>a)&(mask>>b)&1)return 3*i+1;
    }
    if(!mask)return 12;
    B f=__builtin_ctz(unsigned(mask));
    return 3*axis(f)+2*(f!=faces[axis(f)]);
}
inline void prepare(unsigned depth=8){
    check(depth>0&&depth<hist.size()&&!active,"invalid boundary setup");
    Layer& shell=joint?united:hist[depth];
    check(!joint||depth==8,"union depth");
    bounds.resize(shell.size());
    parallel(shell.size(),[&](U e){
        auto& rows=shell[e];
        if(rows.empty())return;
        std::unordered_map<L,B> masks;
        masks.reserve(rows.size());
        for(B group=0;group<=joint;group++){
            const auto& layers=history(group);
            std::unordered_map<L,B> inward;
            inward.reserve(layers[depth][e].size());
            for(auto a:graph.incoming[e])for(L x:layers[depth-1][a.from]){
                L y=payload(group,x,a);
                L best=y;
                B mask=1u<<halfprune::inward(graph,a,0);
                for(S g:graph.ties[e]){
                    L z=payload(group,y,{e,g,16});
                    if(z>best)continue;
                    if(z<best){best=z;mask=0;}
                    mask|=1u<<halfprune::inward(graph,a,g);
                }
                inward[best]|=mask;
            }
            for(L x:layers[depth][e]){
                auto i=inward.find(x);
                check(i!=inward.end()&&i->second,"missing inward arc");
                masks.emplace(joint?x&MASK:x,255).first->second&=i->second;
            }
        }
        check(masks.size()==rows.size(),"wrong inward population");
        Cuts sizes{};
        std::vector<B> tags;
        tags.reserve(rows.size());
        for(L x:rows){
            B k=classify(masks.at(x));
            tags.push_back(k);
            ++sizes[k];
        }
        auto& cuts=bounds[e];
        for(B i=1;i<13;i++)cuts[i]=cuts[i-1]+sizes[i-1];
        Cuts next=cuts;
        Bucket sorted(rows.size());
        for(U j=0;j<rows.size();j++)sorted[next[tags[j]]++]=rows[j];
        rows.swap(sorted);
    });
    active=&shell;
    std::array<L,3> totals{};
    for(U e=0;e<shell.size();e++){
        auto& c=bounds[e];
        totals[2]+=shell[e].size()-c[12];
        for(U j=0;j<12;j++)totals[j%3==1]+=c[j+1]-c[j];
    }
    cout<<"inward single "<<totals[0]<<" double "<<totals[1]<<" unknown "<<totals[2]
        <<" elapsed_s "<<seconds()<<endl;
}
inline std::pair<U,U> excluded(const Layer& shell,const Route& r){
    if(&shell!=active||!r.extra())return {0,0};
    A a=r.links[r.n-2];
    B old=a.m&7;
    B f=halfprune::inward(graph,a,r.links[r.n-1].g);
    B i=3*axis(f);
    bool both=old>halfprune::opposite[old]||
        (r.extra()>=2&&halfprune::boundary(graph,r.links[r.n-3],a)==halfprune::pair);
    auto& c=bounds[r.src];
    if(both)return {c[i],c[i+3]};
    if(f==faces[axis(f)])return {c[i],c[i+2]};
    return {c[i+1],c[i+3]};
}
}
