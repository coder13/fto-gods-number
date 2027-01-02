// Exact incidence distribution over independently balanced centre palettes.
// This relaxes legality, so the maximum bounds every legal state.
#define FAMILY_WAVE_LIBRARY
#include "family_wave_ball.cpp"
using Colour=array<B,12>;
int main()try{
    setup();map<E,int> edges;
    for(int i=0;i<81;i++)edges.emplace(edge(H[1].trits[i]),i);
    vector<P> right(933120);
    for(int c=0;c<11520;c++)for(int t=0;t<81;t++)
        right[c*81+t]=prod(H[1].core[c],H[1].trits[t]);
    set<P> candidates;
    for(int c=0;c<11520;c++)for(int t=0;t<81;t++){
        P a=prod(H[0].core[c],H[0].trits[t]);
        for(P r:rot){
            P ar=prod(a,r);
            auto ci=H[1].index.find(corner(ar));if(ci==H[1].index.end())continue;
            auto ei=edges.find(edge(ar));if(ei==edges.end())continue;
            ck(candidates.insert(prod(ar,inv(right[ci->second*81+ei->second]))).second,"duplicate relative");
        }
    }
    ck(candidates.size()==11520,"relative count");
    Colour seed{0,0,0,1,1,1,2,2,2,3,3,3};
    vector<Colour> colours;
    do{colours.push_back(seed);}while(next_permutation(seed.begin(),seed.end()));
    ck(colours.size()==369600,"colours");
    vector<vector<int>> left(colours.size()),rightFixed;
    int viable=0,identity=-1;
    auto perm=[](const E& sites,const P& h){
        Colour p;
        for(int j=0;j<12;j++){
            int k=find(sites.begin(),sites.end(),h[sites[j]])-sites.begin();
            ck(k<12,"palette");p[j]=k;
        }return p;
    };
    auto fixed=[](const Colour& c,const Colour& p){
        for(int j=0;j<12;j++)if(c[j]!=c[p[j]])return false;
        return true;
    };
    for(auto& h:candidates){
        auto a=perm(A,h),b=perm(Bset,h);
        vector<int> fa,fb;
        for(int i=0;i<int(colours.size());i++){
            if(fixed(colours[i],a))fa.push_back(i);
            if(fixed(colours[i],b))fb.push_back(i);
        }
        if(fa.empty()||fb.empty())continue;
        int k=rightFixed.size();
        if(h==id)identity=k;
        rightFixed.push_back(move(fb));
        for(int i:fa)left[i].push_back(k);
        viable++;
    }
    ck(identity>=0&&rightFixed[identity].size()==colours.size(),"identity");
    vector<uint16_t> count(colours.size());
    vector<int> touched;map<int,L> dist;
    int maxA=0,maxB=0;
    for(int i=0;i<int(colours.size());i++){
        ck(find(left[i].begin(),left[i].end(),identity)!=left[i].end(),"identity left");
        for(int h:left[i])if(h!=identity)for(int j:rightFixed[h]){
            if(count[j]++==0)touched.push_back(j);
        }
        dist[1]+=colours.size()-touched.size();
        for(int j:touched){dist[1+count[j]]++;count[j]=0;}
        touched.clear();
    }
    L mass=0,weight=0;
    for(auto [n,k]:dist){mass+=k;weight+=n*k;}
    ck(mass==L(369600)*369600,"mass");
    cout<<"viable "<<viable<<" mass "<<mass<<" weighted "<<weight<<" max "<<dist.rbegin()->first<<endl;
    for(auto [n,k]:dist)cout<<"count "<<n<<" "<<k<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
