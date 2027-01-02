#pragma once
// K0 analogue of six_graph.hpp. Read Spec from six_half.write after the
// ordinary twist_packed model. Arc g encodes F_lifts[g/576] followed by
// group_actions()[g%576]. The latter is always active. Use uint32_t
// for edge ids. N applies to 33/34; use spec.expected in generic code.
#include <algorithm>
#include <array>
#include <cstdint>
#include <map>
#include <stdexcept>
#include <unordered_map>
#include <vector>
namespace sixhalf {
using B=uint8_t;
using S=uint16_t;
using L=uint64_t;
using Edge=std::array<B,12>;
using State=std::array<B,60>;
using U=uint32_t;
constexpr unsigned G=576,N=208696,BASE=416888;
struct Spec {
    State lifts[8];
    S corner[8][11520];
    B active[G];
    U expected,fixed;
};
static_assert(sizeof(Spec)==8*60+8*11520*2+G+8);
inline void check(bool b,const char* s){ if(!b)throw std::runtime_error(s); }
inline L code(const Edge& x){L v=0;for(auto a:x)v=v*16+(a-24);return v;}
struct Link{U from;S g;B m;};
struct Arc{U to;S g;};
struct Graph {
    std::vector<Edge> edges;
    // Nonidentity stabilizers only, applied to a canonical-edge row.
    std::vector<std::vector<S>> ties;
    // Incoming vectors contain m=0..15 only. Outgoing arrays include
    // identity m=16, in particular translatedOut[e][16] is the t link.
    std::vector<std::vector<Link>> incoming,translatedIncoming;
    std::vector<std::array<Arc,17>> out,translatedOut;
    std::unordered_map<L,U> index;
    struct Choice {Edge sites;std::array<S,12> select;};
    std::array<Choice,96> choices;
    std::array<Edge,8*G> colors;
    std::array<Edge,G> sites;
    // undoMove is defined only on active indices.
    std::array<std::array<B,16>,G> undoMove;
    void init(const State* moves,const State* pos,const State* col,const Spec& spec){
        std::vector<State> distinct;
        for(auto& row:choices)row.select.fill(65535);
        for(unsigned g=0;g<G;g++){
            if(!spec.active[g])continue;
            unsigned k=std::find(distinct.begin(),distinct.end(),pos[g])-distinct.begin();
            if(k==distinct.size())distinct.push_back(pos[g]);
            check(k<24,"site action");
            for(int j=0;j<12;j++)sites[g][j]=pos[g][j+24]-24;
            for(int m=0;m<16;m++){
                int n=0;
                for(;n<16;n++){
                    int j=0;
                    while(j<60 && pos[g][moves[n][j]]==moves[m^8][pos[g][j]])++j;
                    if(j==60)break;
                }
                check(n<16,"turn conjugation");
                undoMove[g][m]=n;
            }
            for(unsigned h=0;h<8;h++){
                auto& c=colors[h*G+g];
                for(int j=0;j<12;j++)c[j]=col[g][spec.lifts[h][24+j]];
                if(h>=4)continue;
                auto& row=choices[h*24+k];
                row.sites=sites[g];
                unsigned i=std::find(c.begin(),c.end(),24)-c.begin();
                check(i<12&&row.select[i]==65535,"edge normalization");
                row.select[i]=h*G+g;
            }
        }
        check(distinct.size()==24,"site count");
        for(auto& row:choices)for(S g:row.select)check(g<4*G,"missing edge action");
    }
    std::pair<Edge,S> canonical(const Edge& x,std::vector<S>* extra=nullptr)const{
        Edge best{};best.fill(255);
        S pick=65535;
        if(extra)extra->clear();
        for(const auto& row:choices){
            auto& p=row.sites;
            S g=row.select[x[p[0]]-24];
            const auto& c=colors[g];
            int j=1;
            while(j<12&&c[x[p[j]]-24]==best[j])++j;
            if(j==12){if(extra)extra->push_back(g);continue;}
            if(c[x[p[j]]-24]>best[j])continue;
            if(extra)extra->clear();
            pick=g;best[0]=24;
            for(;j<12;j++)best[j]=c[x[p[j]]-24];
        }
        return {best,pick};
    }
    Edge apply(const Edge& x,S g)const{
        Edge y;
        for(int j=0;j<12;j++)y[j]=colors[g][x[sites[g%G][j]]-24];
        return y;
    }
    void build(const Edge* ordinary,const State* moves,const State* pos,
               const State* col,const Spec& spec){
        check(edges.empty(),"graph already built");
        init(moves,pos,col,spec);
        const U n=spec.expected;
        check(n>=207900&&n<=BASE*2&&spec.active[0],"invalid graph size or identity");
        edges.reserve(n);index.reserve(n);
        ties.resize(n);incoming.resize(n);translatedIncoming.resize(n);
        out.resize(n);translatedOut.resize(n);
        // The ordinary group splits into P K0 and one other coset. An
        // ordinary minimum alone might miss the other half of its orbit.
        S split=0;
        while(split<G&&spec.active[split])++split;
        check(split<G,"missing complementary action");
        Edge other{};
        for(int j=0;j<12;j++)sites[split][j]=pos[split][24+j]-24;
        L mass=0;
        for(U i=0;i<BASE;i++){
            const auto& x=ordinary[i];
            for(int j=0;j<12;j++)other[j]=col[split][x[sites[split][j]]];
            for(auto raw:{x,other}){
                auto rep=canonical(raw).first;
                U e=edges.size();
                if(!index.emplace(code(rep),e).second)continue;
                check(e<n,"too many edge classes");
                edges.push_back(rep);
                auto [y,g]=canonical(rep,&ties[e]);
                check(y==rep&&g==0,"identity normalization");
                U stabilizer=1+ties[e].size();
                check(1152%stabilizer==0,"bad stabilizer");
                mass+=1152/stabilizer;
                for(S a:ties[e])check(a&&apply(rep,a)==rep,"bad tie");
            }
        }
        check(edges.size()==n&&mass==239500800,"edge census");
        for(U e=0;e<n;e++){
            for(B m=0;m<=16;m++){
                Edge x;
                for(int j=0;j<12;j++)x[j]=edges[e][moves[m][j+24]-24];
                for(int t=0;t<2;t++){
                    auto [y,g]=canonical(t?apply(x,4*G):x);
                    U d=index.at(code(y));
                    S a=g+t*4*G;
                    check(apply(x,a)==y,"wrong edge transport");
                    (t?translatedOut:out)[e][m]={d,a};
                    if(m<16)(t?translatedIncoming:incoming)[d].push_back({e,a,m});
                }
            }
        }
        unsigned fixed=0;
        for(U e=0;e<n;e++){
            auto t=translatedOut[e][16].to;
            fixed+=(e==t);
            check(out[e][16].to==e&&out[e][16].g==0,"identity link");
            check(translatedOut[t][16].to==e&&ties[t].size()==ties[e].size(),"target involution");
            for(B m=0;m<16;m++){
                check(translatedOut[e][m].to==translatedOut[out[e][m].to][16].to,"target after move");
                for(auto* links:{&out,&translatedOut}){
                    auto a=(*links)[e][m];
                    B n=undoMove[a.g%G][m];
                    check((*links)[a.to][n].to==e,"wrong reverse link");
                }
            }
        }
        check(fixed==spec.fixed,"target fixed count");
    }
};
} // namespace sixhalf
