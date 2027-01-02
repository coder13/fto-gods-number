#pragma once
// Exact quotient graph shared by 31 and 32. Coordinates are the native
// model's edge labels 24..35. A transport g on a moved row means
//   F_lifts[g / 576] followed by (pos[g % 576], col[g % 576]).
// A translated link already includes t31. For 32 also flip the corner
// before minimization over all ties at the destination.
#include <algorithm>
#include <array>
#include <cstdint>
#include <map>
#include <stdexcept>
#include <unordered_map>
#include <vector>
namespace sixgraph {
using B=uint8_t;
using S=uint16_t;
using L=uint64_t;
using Edge=std::array<B,12>;
using State=std::array<B,60>;
constexpr unsigned G=576,N=52600,BASE=416888;
inline void check(bool b,const char* s){ if(!b)throw std::runtime_error(s); }
inline L code(const Edge& x){L v=0;for(auto a:x)v=v*16+(a-24);return v;}
struct Link{S from,g;B m;};
struct Arc{S to,g;};
struct Graph {
    std::vector<Edge> edges;
    // Nonidentity stabilizers only, applied to a canonical-edge row.
    std::vector<std::vector<S>> ties;
    // Incoming vectors contain m=0..15 only. Outgoing arrays include
    // identity m=16, in particular translatedOut[e][16] is the t link.
    std::vector<std::vector<Link>> incoming,translatedIncoming;
    std::vector<std::array<Arc,17>> out,translatedOut;
    std::unordered_map<L,S> index;
    struct Choice {Edge sites;std::array<S,12> select;};
    std::array<Choice,384> choices;
    std::array<Edge,16*G> colors;
    std::array<Edge,G> sites;
    std::array<std::array<B,16>,G> undoMove;
    void init(const State* moves,const State* pos,const State* col,const State* lifts){
        std::vector<State> distinct;
        for(auto& row:choices)row.select.fill(65535);
        for(unsigned g=0;g<G;g++){
            unsigned k=std::find(distinct.begin(),distinct.end(),pos[g])-distinct.begin();
            if(k==distinct.size())distinct.push_back(pos[g]);
            check(k<48,"site action");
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
            for(unsigned h=0;h<16;h++){
                auto& c=colors[h*G+g];
                for(int j=0;j<12;j++)c[j]=col[g][lifts[h][24+j]];
                if(h>=8)continue;
                auto& row=choices[h*48+k];
                row.sites=sites[g];
                unsigned i=std::find(c.begin(),c.end(),24)-c.begin();
                check(i<12&&row.select[i]==65535,"edge normalization");
                row.select[i]=h*G+g;
            }
        }
        check(distinct.size()==48,"site count");
        for(auto& row:choices)for(S g:row.select)check(g<8*G,"missing edge action");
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
               const State* col,const State* lifts){
        check(edges.empty(),"graph already built");
        init(moves,pos,col,lifts);
        edges.reserve(N);index.reserve(N);
        ties.resize(N);incoming.resize(N);translatedIncoming.resize(N);
        out.resize(N);translatedOut.resize(N);
        // Every minimum in the enlarged action is also an ordinary minimum.
        L mass=0;
        for(unsigned i=0;i<BASE;i++){
            const auto& x=ordinary[i];
            auto [rep,g]=canonical(x);
            if(rep!=x)continue;
            unsigned e=edges.size();
            check(e<N&&g==0&&index.emplace(code(x),e).second,"bad representative");
            edges.push_back(x);
            canonical(x,&ties[e]);
            unsigned stabilizer=1+ties[e].size();
            check(4608%stabilizer==0,"bad stabilizer");
            mass+=4608/stabilizer;
            for(S a:ties[e])check(a&&apply(x,a)==x,"bad tie");
        }
        check(edges.size()==N&&mass==239500800,"edge census");
        for(S e=0;e<N;e++){
            for(B m=0;m<=16;m++){
                Edge x;
                for(int j=0;j<12;j++)x[j]=edges[e][moves[m][j+24]-24];
                for(int t=0;t<2;t++){
                    auto [y,g]=canonical(t?apply(x,8*G):x);
                    S d=index.at(code(y));
                    S a=g+t*8*G;
                    check(apply(x,a)==y,"wrong edge transport");
                    (t?translatedOut:out)[e][m]={d,a};
                    if(m<16)(t?translatedIncoming:incoming)[d].push_back({e,a,m});
                }
            }
        }
        unsigned fixed=0;
        for(S e=0;e<N;e++){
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
        check(fixed==484,"target fixed count");
    }
};
} // namespace sixgraph
