// Full edge-only quotient distance to the solved frames.
// Input: pair_minimum.py write_actions, then 16 edge moves, solved edge,
// then the --edge-census output (hex row and stabilizer).
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <queue>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Row = array<int,12>;
using U = uint32_t;
using Key = uint64_t;
Row sites[48], labels[48][12], moves[16];
Key code(const Row& r) {
    Key k=0;
    for(int v:r) k=(k<<4)|v;
    return k;
}
Row canonical(const Row& r) {
    Row best; best.fill(15);
    for(int h=0;h<48;h++) {
        const auto& p=sites[h];
        const auto& c=labels[h][r[p[0]]];
        int j=0;
        while(j<12 && c[r[p[j]]]==best[j]) j++;
        if(j<12 && c[r[p[j]]]<best[j])
            for(;j<12;j++) best[j]=c[r[p[j]]];
    }
    return best;
}
int main() {
    for(int h=0;h<48;h++) {
        for(auto& v:sites[h]) cin>>v;
        for(auto& row:labels[h]) for(auto& v:row) cin>>v;
    }
    for(auto& row:moves) for(auto& v:row) cin>>v;
    string text;
    cin>>text;
    if(!cin || text.size()!=12) throw runtime_error("solved");
    Row solved;
    auto parse=[](char c){return c>='a'?c-'a'+10:c-'0';};
    for(int j=0;j<12;j++)solved[j]=parse(text[j]);
    vector<Row> rows;
    vector<int> stabs;
    unordered_map<Key,U> ids;
    uint64_t mass=0;
    int stab;
    while(cin>>text>>stab) {
        if(text.size()!=12 || !stab || 576%stab)throw runtime_error("census row");
        Row r;
        for(int j=0;j<12;j++)r[j]=parse(text[j]);
        if(canonical(r)!=r || !ids.emplace(code(r),rows.size()).second)
            throw runtime_error("noncanonical or duplicate");
        rows.push_back(r);stabs.push_back(stab);mass+=576/stab;
    }
    if(rows.size()!=416888 || mass!=239500800)throw runtime_error("census mass");
    vector<array<U,16>> arcs(rows.size());
    for(U i=0;i<rows.size();i++) for(int m=0;m<16;m++) {
        Row next;
        for(int j=0;j<12;j++)next[j]=rows[i][moves[m][j]];
        auto it=ids.find(code(canonical(next)));
        if(it==ids.end())throw runtime_error("missing neighbour");
        arcs[i][m]=it->second;
    }
    // Quotient edges need not retain the move name, but must be reversible.
    for(U i=0;i<rows.size();i++)for(U j:arcs[i])
        if(find(arcs[j].begin(),arcs[j].end(),i)==arcs[j].end())
            throw runtime_error("nonreversible quotient");
    U root=ids.at(code(canonical(solved)));
    vector<int> dist(rows.size(),-1);
    queue<U> q; q.push(root);dist[root]=0;
    while(!q.empty()) {
        U u=q.front();q.pop();
        for(U v:arcs[u])if(dist[v]<0){dist[v]=dist[u]+1;q.push(v);}
    }
    map<int,uint64_t> hist,weighted;
    for(U i=0;i<rows.size();i++) {
        int d=dist[i];
        if(d<0)throw runtime_error("unreachable");
        if(d>0 && none_of(arcs[i].begin(),arcs[i].end(),
            [&](U j){return dist[j]==d-1;}))throw runtime_error("no descent");
        for(U j:arcs[i])if(dist[j]>d+1)throw runtime_error("distance inequality");
        hist[d]++;weighted[d]+=576/stabs[i];
    }
    cout<<"{\"classes\":"<<rows.size()<<",\"mass\":"<<mass<<",\"histogram\":{";
    bool first=true;
    for(auto [d,n]:hist){if(!first)cout<<",";first=false;cout<<"\""<<d<<"\":"<<n;}
    cout<<"},\"weighted_histogram\":{";
    first=true;
    for(auto [d,n]:weighted){if(!first)cout<<",";first=false;cout<<"\""<<d<<"\":"<<n;}
    U far=0;
    for(U i=0;i<rows.size();i++)if(dist[i]>dist[far])far=i;
    Row current=rows[far], initial=current;
    vector<int> path;
    while(dist[ids.at(code(canonical(current)))]>0) {
        int d=dist[ids.at(code(canonical(current)))];
        bool found=false;
        for(int m=0;m<16;m++) {
            Row next;
            for(int j=0;j<12;j++)next[j]=current[moves[m][j]];
            if(dist[ids.at(code(canonical(next)))]==d-1) {
                current=next;path.push_back(m);found=true;break;
            }
        }
        if(!found)throw runtime_error("witness descent");
    }
    cout<<"},\"diameter_to_goal\":"<<hist.rbegin()->first<<",\"farthest_edge\":\"";
    const char* hex="0123456789ab";
    for(int x:initial)cout<<hex[x];
    cout<<"\",\"edge_solution\":[";
    for(size_t i=0;i<path.size();i++){if(i)cout<<",";cout<<path[i];}
    cout<<"]}\n";
}
