// Propagate verified full-family words across one face-turn boundary.
// Reuses the existing native model, canonicalization and path operations.
#define main original_trace_main
#include "../../lower/h200/global_trace.cpp"
#undef main

// Move the inverse boundary turn through any commuting prefix.
#ifdef FTO_WIDE
static Path transferAdjacent(const Path& w,B m){
    Path v{};
    if(!w[0])return v;
    for(int j=1;j<w[0];j++){
        if(w[j]%8==m%8){
            v[0]=1;
            for(int k=1;k<j;k++)v[v[0]++]=w[k];
            if(w[j]!=m)v[v[0]++]=m;
            for(int k=j+1;k<w[0];k++)v[v[0]++]=w[k];
            return v;
        }
        if(!commutes[m^8][w[j]])break;
    }
    if(w[0]<24){
        v[0]=w[0]+1;v[1]=m^8;
        copy(w.begin()+1,w.begin()+w[0],v.begin()+2);
    }
    return v;
}
#else
#define transferAdjacent adjacent
#endif

#if defined(FTO_THREE)
constexpr int P=4096;
#elif defined(FTO_TWO)
constexpr int P=256;
#else
constexpr int P=16;
#endif
struct TransferPlan {
    bool active=false;
    U g=0;
    int row=0;
    vector<U> stab;
};
static map<Body,int> targetRows;
static map<int,set<U>> gaps;
static map<pair<int,U>,Path> results;

int main(){
    model();
    setup(); // initializes the move renaming tables and checks wanted bodies
    ifstream targets("gaps.txt");
    string raw;
    int row;
    U corner;
    while(targets>>raw>>row>>corner){
        Body b=readhex<36>(raw);
        check(canon(b).first==b && corner<N,"gap key");
        targetRows[b]=row;
        gaps[row].insert(corner);
    }
    ifstream sources("sources.txt");
    unsigned long long attempts=0,offered=0;
    auto makePlans=[&](const Body& b){
        vector<pair<int,TransferPlan>> plans;
        for(int k=0;k<P;k++){
            B m=k%16;
#if defined(FTO_THREE)
            B n=(k/16)%16, o=k/256;
            if(n%8==m%8 || o%8==n%8)continue;
            auto [key,g]=canon(moved(moved(moved(b,m),n),o));
#elif defined(FTO_TWO)
            B n=k/16;
            if(n%8==m%8)continue;
            auto [key,g]=canon(moved(moved(b,m),n));
#else
            auto [key,g]=canon(moved(b,m));
#endif
            auto it=targetRows.find(key);
            if(it==targetRows.end())continue;
            TransferPlan p;
            p.active=true;p.g=g;p.row=it->second;p.stab=stabilizer(key);
            plans.emplace_back(k,std::move(p));
        }
        return plans;
    };
    auto offer=[&](const vector<pair<int,TransferPlan>>& plans,U i,const Path& path){
        for(const auto& [k,p]:plans){
            B m=k%16;
#if defined(FTO_THREE)
            B n=(k/16)%16, o=k/256;
#elif defined(FTO_TWO)
            B n=k/16;
#endif
            ++attempts;
            Path v=transferAdjacent(path,m);
#if defined(FTO_THREE)
            v=transferAdjacent(v,n);
            v=transferAdjacent(v,o);
#elif defined(FTO_TWO)
            v=transferAdjacent(v,n);
#endif
            if(!v[0])continue;
            U j=turns[m][i];
#if defined(FTO_THREE)
            j=turns[n][j];
            j=turns[o][j];
#elif defined(FTO_TWO)
            j=turns[n][j];
#endif
            j=act[p.g][j];
            U best=j,h=0;
            for(U t:p.stab)if(act[t][j]<best){best=act[t][j];h=t;}
            if(!gaps[p.row].count(best))continue;
            Path out{};out[0]=v[0];
            for(B k=1;k<v[0];k++)out[k]=renameTurn[h][renameTurn[p.g][v[k]]];
            auto& old=results[{p.row,best}];
            if(!old[0]||out[0]<old[0])old=out;
            ++offered;
        }
    };
    string file;
    while(sources>>file){
        ifstream in(file);
        string tag;
        check(bool(in>>tag>>raw)&&tag=="FTO1","source header");
        Body b=readhex<36>(raw);
        auto plans=makePlans(b);
        string w;
        for(U i=0;i<N;i++){
            check(bool(in>>w),"truncated family");
            offer(plans,i,parsePath(w));
        }
        check(!(in>>w),"extra source rows");
    }
    ifstream singles("individual.txt");
    Body previous{};
    bool ready=false;
    vector<pair<int,TransferPlan>> plans;
    U i;
    string w;
    while(singles>>raw>>i>>w){
        Body b=readhex<36>(raw);
        check(i<N,"individual corner");
        if(!ready||b!=previous){plans=makePlans(b);previous=b;ready=true;}
        offer(plans,i,parsePath(w));
    }
    ofstream out("transfers.tsv");
    for(auto& [key,w]:results){
        out<<key.first<<'\t'<<key.second<<'\t';
        for(B i=1;i<w[0];i++)out<<"0123456789abcdef"[w[i]];
        if(w[0]==1)out<<'-';
        out<<'\n';
    }
    cerr<<"attempts "<<attempts<<" offers "<<offered<<" distinct "<<results.size()<<endl;
}
