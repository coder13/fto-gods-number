// Measure exact corner masks on a deterministic cross-side panel.
#define FAMILY_CROSS_LIBRARY
#include "family_wave_cross.cpp"
using namespace atlas;
bool covered(const cross::Side& side,int i){
    C c;
    for(int j=0;j<24;j++)c[j]=side.col[rows[i][side.pos[j]]];
    auto idx=ledgers.rank(c);
    auto& metricA=metric[0];
    for(auto& s:side.src){
        Ball b=s.get(idx);
        if(metricA.path[metricA.walk(side.base,b.a)].n<=b.r)return true;
    }
    return false;
}
int main(int argc,char**argv)try{
    ios::sync_with_stdio(false);cin.tie(nullptr);
    ck(argc==6,"bodies complete prior output count");
    init();ifstream in(argv[1]);string s;
    while(in>>s)roots.push_back({parseBody(s),{}});
    ck(in.eof()&&roots.size(),"bodies");partition();ledgers.load(argv[2]);
    cross::build();cross::Join join;join.read(argv[3]);
    cross::pairBlocks([&](int j,int a,int k,int b,int g,P y){join.add(j,a,k,b,g,y);});
    int count=stoi(argv[5]);ck(count>0,"count");
    vector<pair<uint64_t,const pair<const P,cross::Found>*>> sample;
    for(auto& item:join.all)if(!join.known.count(item.first)){
        uint64_t h=0xcbf29ce484222325ULL;
        for(auto b:item.first){h^=b;h*=0x100000001b3ULL;}
        h^=h>>30;h*=0xbf58476d1ce4e5b9ULL;h^=h>>27;
        sample.emplace_back(h,&item);
    }
    sort(sample.begin(),sample.end(),[](auto a,auto b){
        return a.first!=b.first?a.first<b.first:a.second->first<b.second->first;
    });
    ofstream out(argv[4]);ck(bool(out),"output");
    auto t=Clock::now();L totalA=0,totalB=0,totalUnion=0;
    int capacity=0,complete=0,best=0;
    for(int z=0;z<min(count,int(sample.size()));z++){
        auto& [key,hit]=*sample[z].second;auto m=hit.m;
        cross::Side a(m.first,m.v,0),b(m.second,m.w,m.g);
        int na=0,nb=0,nu=0;
        for(int i=0;i<K;i++){
            bool x=covered(a,i),y=covered(b,i);
            na+=x;nb+=y;nu+=x||y;
        }
        totalA+=na;totalB+=nb;totalUnion+=nu;capacity+=na+nb>=K;
        complete+=nu==K;best=max(best,nu);
        out<<text(key)<<" "<<na<<" "<<nb<<" "<<nu<<"\n";
    }
    ck(bool(out),"write");
    cout<<"sample "<<min(count,int(sample.size()))<<" A "<<totalA<<" B "<<totalB
        <<" union "<<totalUnion<<" capacity_possible "<<capacity<<" complete "<<complete
        <<" best "<<best<<" mask_ms "<<millis(t)<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
