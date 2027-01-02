// Exact corner + one named centre-palette Schreier graph, modulo symmetries.
// Input tables are produced and checked by global_checker_corner_palette.py.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr int C=11520, P=369600, S=288, M=16;
using Palette=array<uint8_t,12>;
uint16_t cm[C][M], cs[C][S];
uint8_t mp[M][12], sp[S][12], sc[S][4];
uint32_t pm[M][P];
vector<uint32_t> ps[S];
int factorial[13];
int ways(const array<int,4>& counts,int n) {
    int v=factorial[n];
    for(int x:counts)v/=factorial[x];
    return v;
}
Palette unrank(int rank) {
    array<int,4> counts{3,3,3,3}; Palette out{};
    for(int i=0;i<12;i++) {
        bool found=false;
        for(int c=0;c<4;c++)if(counts[c]) {
            --counts[c]; int n=ways(counts,11-i);
            if(rank<n){out[i]=c;found=true;break;}
            rank-=n; ++counts[c];
        }
        if(!found)throw runtime_error("unrank");
    }
    if(rank)throw runtime_error("rank remainder");
    return out;
}
int rank_palette(const Palette& p) {
    array<int,4> counts{3,3,3,3}; int rank=0;
    for(int i=0;i<12;i++) {
        int c=p[i];
        for(int j=0;j<c;j++)if(counts[j]) {
            --counts[j];rank+=ways(counts,11-i);++counts[j];
        }
        if(--counts[c]<0)throw runtime_error("colour count");
    }
    return rank;
}
template<class T> void read_table(T& x) {
    cin.read(reinterpret_cast<char*>(&x),sizeof(x));
    if(!cin)throw runtime_error("input");
}
int main(int argc, char** argv) {
    if(argc!=2)throw runtime_error("distance output path required");
    read_table(cm);read_table(cs);read_table(mp);read_table(sp);read_table(sc);
    factorial[0]=1; // Rank uses factorial only through 12, which fits int.
    for(int i=1;i<=12;i++)factorial[i]=factorial[i-1]*i;
    for(auto& v:ps)v.resize(P);
    for(int i=0;i<P;i++) {
        Palette p=unrank(i);
        if(rank_palette(p)!=i)throw runtime_error("rank round trip");
        for(int m=0;m<M;m++){
            Palette q;for(int j=0;j<12;j++)q[j]=p[mp[m][j]];
            pm[m][i]=rank_palette(q);
        }
        for(int s=0;s<S;s++){
            Palette q;for(int j=0;j<12;j++)q[j]=sc[s][p[sp[s][j]]];
            ps[s][i]=rank_palette(q);
        }
    }
    vector<int> reps, rep(C), rid(C,-1);
    vector<vector<int>> ties(C);
    for(int c=0;c<C;c++) {
        int low=*min_element(cs[c],cs[c]+S);rep[c]=low;
        for(int s=0;s<S;s++)if(cs[c][s]==low)ties[c].push_back(s);
        if(low==c){rid[c]=reps.size();reps.push_back(c);}
    }
    for(int c=0;c<C;c++)if(rid[rep[c]]<0)throw runtime_error("corner orbit");
    auto canon=[&](int c,int p) {
        uint32_t low=P;
        for(int s:ties[c])low=min(low,ps[s][p]);
        return rid[rep[c]]*P+int(low);
    };
    uint32_t ng;read_table(ng);
    vector<pair<uint16_t,uint32_t>> goals(ng);
    for(auto& g:goals){read_table(g.first);read_table(g.second);}
    size_t slots=size_t(reps.size())*P;
    vector<uint8_t> dist(slots,255);vector<uint32_t> queue;queue.reserve(slots);
    for(auto [c,p]:goals){int id=canon(c,p);if(dist[id]==255){dist[id]=0;queue.push_back(id);}}
    for(size_t head=0;head<queue.size();head++) {
        uint32_t id=queue[head];int c=reps[id/P],p=id%P;
        for(int m=0;m<M;m++) {
            int next=canon(cm[c][m],pm[m][p]);
            if(dist[next]==255){
                if(dist[id]>=254)throw runtime_error("distance overflow");
                dist[next]=dist[id]+1;queue.push_back(next);
            }
        }
    }
    vector<uint64_t> hist, mass_hist;
    for(uint32_t id:queue) {
        int d=dist[id];if(d>=int(hist.size())){hist.resize(d+1);mass_hist.resize(d+1);}hist[d]++;
        int c=reps[id/P],p=id%P;
        // The corner orbit has size 288 / |Stab(c)|. The remaining
        // stabilizer acts on the palette; count its distinct images.
        array<uint32_t,S> images;
        int ni=0;
        for(int s:ties[c]) {
            uint32_t v=ps[s][p];
            if(find(images.begin(),images.begin()+ni,v)==images.begin()+ni)images[ni++]=v;
        }
        mass_hist[d]+=uint64_t(S/ties[c].size())*ni;
        bool descend=d==0;
        for(int m=0;m<M;m++){
            int n=canon(cm[c][m],pm[m][p]);
            if(dist[n]==255||abs(int(dist[n])-d)>1)throw runtime_error("distance inequality");
            descend |= dist[n]+1==d;
        }
        if(!descend)throw runtime_error("no descent");
    }
    cerr<<"checked "<<queue.size()<<" quotient vertices\n";
    ofstream out(argv[1],ios::binary);
    out.write(reinterpret_cast<const char*>(dist.data()),dist.size());
    if(!out)throw runtime_error("distance output");
    cout<<"{\"corner_representatives\":"<<reps.size()<<",\"slots\":"<<slots
        <<",\"reached\":"<<queue.size()<<",\"histogram\":[";
    for(size_t i=0;i<hist.size();i++){if(i)cout<<",";cout<<hist[i];}
    cout<<"],\"raw_mass_histogram\":[";
    for(size_t i=0;i<mass_hist.size();i++){if(i)cout<<",";cout<<mass_hist[i];}
    cout<<"]}\n";
}
