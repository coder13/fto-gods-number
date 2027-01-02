// Exact weighted closure on the edge projection of palette-preserving ≤6 words.
// This cannot certify full-state coverage or unrestricted move distances.
#define GUIDE_LIBRARY
#include "../guided.cpp"
namespace closure {
using namespace guide;
struct Gen{Edge12 p;U cost;};
void run(const char* path,const char* budgets,U lo,U hi){
    array<B,24> limit;ifstream limits(budgets,ios::binary);
    limits.read((char*)limit.data(),24);check(bool(limits)&&limits.peek()==EOF,"budget file");
    for(B b:limit)check(b<=23,"budget");
    ifstream in(path,ios::binary);check(bool(in),"generators open");
    for(U slice=0;slice<24;slice++){
        U n;in.read((char*)&n,sizeof(n));check(bool(in)&&n<10000,"generator count");
        vector<Gen> gen;
        for(U i=0;i<n;i++){
            U rank;in.read((char*)&rank,sizeof(rank));int cost=in.get();
            check(bool(in)&&rank<E&&cost>=0&&cost<=6,"generator row");
            if(cost)gen.push_back({unrank(rank),U(cost)});
        }
        if(slice<lo||slice>=hi)continue;
        check(!gen.empty(),"no generators");
        U minCost=7;for(auto& g:gen)minCost=min(minCost,g.cost);
        vector<B> dist(E,255);array<vector<U>,24> bucket;
        dist[0]=0;bucket[0].push_back(0);L transitions=0;
        array<L,24> hist{};L reached=0;
        for(U d=0;d<=limit[slice];d++)for(size_t i=0;i<bucket[d].size();i++){
            U rank=bucket[d][i];if(dist[rank]!=d)continue;
            hist[d]++;reached++;
            if(d+minCost>limit[slice])continue;
            Edge12 e=unrank(rank);
            for(auto& g:gen){
                U nd=d+g.cost;if(nd>limit[slice])continue;
                Edge12 p;for(U j=0;j<12;j++)p[j]=e[g.p[j]];
                U r=rankEdge(p);transitions++;
                if(nd<dist[r]){dist[r]=nd;bucket[nd].push_back(r);}
            }
            if(seconds()>600)throw runtime_error("closure time cap");
        }
        cerr<<"{\"slice\":"<<slice<<",\"generators\":"<<gen.size()<<",\"min_generator_cost\":"<<minCost
            <<",\"budget\":"<<U(limit[slice])<<",\"reached\":"<<reached<<",\"transitions\":"<<transitions<<",\"cost_hist\":[";
        for(U d=0;d<24;d++)cerr<<(d?",":"")<<hist[d];
        cerr<<"],\"elapsed_s\":"<<seconds()<<"}\n";
    }
    check(in.peek()==EOF,"trailing generators");
}
}
int main(int argc,char**argv)try{
    using namespace closure;
    check(argc==5,"edge-generators.bin edge-budgets.bin slice-lo slice-hi");
    U lo=stoul(argv[3]),hi=stoul(argv[4]);check(lo<hi&&hi<=24,"slice range");
    run(argv[1],argv[2],lo,hi);
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
