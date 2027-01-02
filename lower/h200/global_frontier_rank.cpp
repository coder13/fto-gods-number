// Screen the full set of 11-turn intermediary patterns by three
// independent ceilings. Reconstruct distinct positions only on demand.
#define FRONTIER_CATALOG_LIBRARY
#include "global_frontier_catalog.cpp"
struct Rank : Catalog {
    struct Record {
        U p,mass,raw,four,eightCap,nineCap,nine,depth;
        U bound()const{return min(raw,min(eightCap,nineCap));}
        I factor()const{return I(mass)*(29393241312033LL+I(range/4)*four);}
    };
    vector<Record> rows;
    struct Score { I score; U i; };
    static bool better(Score x,Score y){
        return x.score==y.score?x.i<y.i:x.score>y.score;
    }
    void select(U k){
        groups();orbits(query(solved).second);prepareMaps();load();
        U n=rep.size();check(k>0&&k<n,"limit");
        vector<Score> sorted;
        ifstream file("catalog-rank",ios::binary);
        rows.resize(n);upper.resize(n);sorted.reserve(n);
        for(U i=0;i<n;i++){
            auto& r=rows[i];read(file,r);
            check(r.p==rep[i]&&r.mass==weight[i]&&r.depth==dist[i]&&r.nine<=r.bound(),"bad rank");
            upper[i]=r.eightCap;
            sorted.push_back({r.factor()*r.bound(),i});
        }
        check(file.peek()==EOF,"extra input");
        partial_sort(sorted.begin(),sorted.begin()+k+1,sorted.end(),better);
        unordered_map<U,U> priorCounts;
        U x,y;
        ifstream old("distinct.tsv");
        while(old>>x>>y)check(priorCounts.emplace(x,y).second,"duplicate control");
        check(priorCounts.size()==256,"prior sample");
        cerr<<"start "<<k<<" "<<seconds()<<endl;
        cout<<"limit "<<k<<" "<<dec(sorted[k].score)<<" "<<rows[sorted[k].i].p<<"\n";
        U used=0;L probes=0;
        auto emit=[&](U i){
            auto& r=rows[i];
            auto it=priorCounts.find(r.p);
            U v;
            if(it!=priorCounts.end()){v=it->second;priorCounts.erase(it);}
            else{v=countAt(i);probes+=r.eightCap;}
            check(r.nine<=v&&v<=r.bound(),"unsafe upper bound");
            cout<<r.p<<" "<<r.mass<<" "<<r.raw<<" "<<r.four<<" "<<r.eightCap
                <<" "<<r.nineCap<<" "<<r.nine<<" "<<r.depth<<" "<<v<<"\n";
            if(++used%256==0){cout.flush();cerr<<"checked "<<used<<" "<<probes<<" "<<seconds()<<endl;}
        };
        for(U j=0;j<k;j++)emit(sorted[j].i);
        // Include the old baseline as candidates even if no longer in
        // the top k. Its old counts pass independent 8+3 replay.
        for(U i=0;i<n&&!priorCounts.empty();i++)if(priorCounts.count(rep[i]))emit(i);
        check(priorCounts.empty()&&cout.good(),"missing rows");
        cerr<<"done "<<used<<" "<<probes<<" "<<seconds()<<endl;
    }
};
int main(int argc,char** argv)try{
    check(argc==2,"expected number of candidates");
    init();Rank c;c.select(stoul(argv[1]));
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
