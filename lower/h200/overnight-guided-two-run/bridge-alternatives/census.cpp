// Count distinct full-puzzle bridge transformations of length at most three.
// This is an edge-projection capacity census, not a full-state coverage test.
#define GUIDE_LIBRARY
#include "../guided.cpp"
#include <map>
int main(int argc,char**argv)try{
    using namespace guide;
    check(argc==3,"model body.hex");
    threads=2;many::init(argv[1],"/dev/null",0);
    ifstream bf(argv[2]);string h;bf>>h;check(h.size()==72,"body");
    State target=solved;
    for(U i=0;i<36;i++)target[24+i]=stoul(h.substr(2*i,2),nullptr,16);
    Side a(0),b(1);Order ab(a,b,target),ba(b,a,target);
    unordered_set<U> seedRanks;
    for(auto* o:{&ab,&ba})for(auto& p:o->byEdge){
        Edge12 e;for(U j=0;j<12;j++)e[j]=B(p.first[j])-24;
        seedRanks.insert(rankEdge(e));
    }
    vector<Edge12> seeds;for(U k:seedRanks)seeds.push_back(unrank(k));
    // BFS deduplicates complete physical transformations at their shortest cost.
    vector<State> trans{moves[16]};vector<U> depth{0};
    unordered_set<string> seen{bytes(trans[0],0,60)};
    array<L,4> transHist{1,0,0,0};
    for(U i=0;i<trans.size();i++)if(depth[i]<3)for(U m=0;m<16;m++){
        State p=mul(trans[i],moves[m]);string key=bytes(p,0,60);
        if(seen.insert(key).second){trans.push_back(p);depth.push_back(depth[i]+1);transHist[depth[i]+1]++;}
    }
    check(trans.size()*seeds.size()<=60000000,"memory preflight");
    vector<U> hits;hits.reserve(trans.size()*seeds.size());
    for(U i=0;i<trans.size();i++){
        State inv=many::inverse(trans[i]);
        array<U,12> src;for(U j=0;j<12;j++)src[j]=inv[24+j]-24;
        for(const Edge12& seed:seeds){
            Edge12 e;for(U j=0;j<12;j++)e[j]=seed[src[j]];
            hits.push_back(rankEdge(e)*4+depth[i]);
        }
    }
    sort(hits.begin(),hits.end());
    array<L,4> minHist{},singleHist{},depthTieHist{};
    map<U,L> mult;L edges=0,total=0;U maxMult=0;
    for(size_t i=0;i<hits.size();){
        U edge=hits[i]/4,d=hits[i]%4;size_t j=i+1,ties=1;
        while(j<hits.size()&&hits[j]/4==edge){if(hits[j]%4==d)ties++;j++;}
        U n=j-i;edges++;total+=n;maxMult=max(maxMult,n);
        minHist[d]++;if(n==1)singleHist[d]++;if(ties>1)depthTieHist[d]++;
        mult[n]++;i=j;
    }
    cerr<<"{\"seed_edges\":"<<seeds.size()<<",\"distinct_full_transformations\":"<<trans.size()
        <<",\"edge_transform_pairs\":"<<total<<",\"reachable_edges\":"<<edges
        <<",\"max_transformations_per_edge\":"<<maxMult<<",\"transformations_by_min_depth\":[";
    for(U i=0;i<4;i++)cerr<<(i?",":"")<<transHist[i];
    cerr<<"],\"edges_by_min_depth\":[";
    for(U i=0;i<4;i++)cerr<<(i?",":"")<<minHist[i];
    cerr<<"],\"edges_with_one_transform_by_min_depth\":[";
    for(U i=0;i<4;i++)cerr<<(i?",":"")<<singleHist[i];
    cerr<<"],\"edges_with_multiple_minimum_transforms_by_depth\":[";
    for(U i=0;i<4;i++)cerr<<(i?",":"")<<depthTieHist[i];
    cerr<<"],\"multiplicity_histogram\":{";
    bool first=true;for(auto [n,c]:mult){cerr<<(first?"":",")<<"\""<<n<<"\":"<<c;first=false;}
    rusage usage{};getrusage(RUSAGE_SELF,&usage);
    cerr<<"},\"maxrss_native\":"<<usage.ru_maxrss<<",\"elapsed_s\":"<<seconds()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
