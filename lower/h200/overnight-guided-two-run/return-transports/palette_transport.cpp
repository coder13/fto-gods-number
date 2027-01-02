// Count short moves that preserve each named palette, allowing edges to move.
// Only projected edge actions are counted. No full-state coverage is claimed.
#define GUIDE_LIBRARY
#include "../guided.cpp"
namespace pt {
using namespace guide;
struct Search {
    array<U,12> sites;array<array<B,12>,16> cmove;
    array<array<B,12>,24> palettes;
    array<unordered_map<U,B>,24> edgeCosts;
    array<array<L,7>,24> wordHits{};
    vector<U> next[17],word;
    Search(const char* file){
        U k=0;for(U f:faces[1])for(U j=36+3*f;j<39+3*f;j++)sites[k++]=j;
        ifstream in(file,ios::binary);check(bool(in),"palettes open");
        for(auto& p:palettes)in.read((char*)p.data(),12);
        check(bool(in)&&in.peek()==EOF,"palettes size");
        for(U m=0;m<16;m++)for(U j=0;j<12;j++){
            U v=find(sites.begin(),sites.end(),moves[m][sites[j]])-sites.begin();
            check(v<12,"palette support");cmove[m][j]=v;
        }
        for(U i=0;i<16;i++)for(U j=0;j<16;j++)
            if(i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i])))
                next[i].push_back(j);
        for(U i=0;i<16;i++)next[16].push_back(i);
    }
    void visit(const Edge12& e,const array<B,12>& c,U last){
        U d=word.size(),rank=rankEdge(e);
        for(U p=0;p<24;p++){
            bool ok=true;
            for(U j=0;j<12;j++)if(palettes[p][c[j]]!=palettes[p][j]){ok=false;break;}
            if(!ok)continue;
            wordHits[p][d]++;
            auto [it,fresh]=edgeCosts[p].emplace(rank,B(d));
            if(!fresh&&d<it->second)it->second=d;
        }
        if(d==6)return;
        for(U m:next[last]){
            array<B,12> nextc;for(U j=0;j<12;j++)nextc[j]=c[cmove[m][j]];
            word.push_back(m);visit(edgeMove(e,m),nextc,m);word.pop_back();
        }
    }
};
}
int main(int argc,char**argv)try{
    using namespace pt;
    check(argc==3||argc==4,"model named-palettes.bin [edge-generators.bin]");threads=2;many::init(argv[1],"/dev/null",0);
    Search s(argv[2]);Edge12 e;array<B,12> c;
    for(U i=0;i<12;i++)e[i]=c[i]=i;
    s.visit(e,c,16);
    if(argc==4){
        ofstream out(argv[3],ios::binary);check(bool(out),"generator output");
        for(auto& row:s.edgeCosts){
            U n=row.size();out.write((char*)&n,sizeof(n));
            for(auto [rank,cost]:row){out.write((char*)&rank,sizeof(rank));out.put(char(cost));}
        }
        check(bool(out),"generator write");
    }
    cerr<<"{\"scope\":\"All canonical words through six preserving each named palette. Edge actions are projections, not covered states.\",\"palettes\":[";
    for(U p=0;p<24;p++){
        array<L,7> h{};for(auto [e,d]:s.edgeCosts[p])h[d]++;
        cerr<<(p?",":"")<<"{\"slice\":"<<p<<",\"distinct_edge_actions\":"<<s.edgeCosts[p].size()<<",\"words_by_depth\":[";
        for(U d=0;d<=6;d++)cerr<<(d?",":"")<<s.wordHits[p][d];
        cerr<<"],\"edge_actions_by_min_depth\":[";
        for(U d=0;d<=6;d++)cerr<<(d?",":"")<<h[d];
        cerr<<"]}";
    }
    cerr<<"],\"elapsed_s\":"<<seconds()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
