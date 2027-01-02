// Test whether the corner-edge-compatible relative center actions form a group.
#define FAMILY_WAVE_LIBRARY
#include "family_wave_ball.cpp"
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
            P h=prod(ar,inv(right[ci->second*81+ei->second]));
            for(int j=0;j<36;j++)ck(h[j]==j,"relative support");
            candidates.insert(h);
        }
    }
    vector<P> generators;set<P> group{id};
    for(P p:candidates){
        if(group.count(p))continue;
        generators.push_back(p);
        vector<P> q(group.begin(),group.end());
        for(size_t j=0;j<q.size();j++)for(P g:generators){
            P z=prod(q[j],g);
            if(!candidates.count(z)){
                cout<<"not_group candidates "<<candidates.size()<<" generators "<<generators.size()
                    <<" generated_before_escape "<<group.size()<<endl;return 0;
            }
            if(group.insert(z).second)q.push_back(z);
        }
    }
    ck(group==candidates,"closure");
    cout<<"group "<<group.size()<<" generators "<<generators.size()<<endl;
    // Enumerate the action on the first balanced palette, then its
    // stabilizers on the second. Weight each first-palette orbit by size.
    using Colour=array<B,12>;
    auto act=[](Colour x,const P& p,const E& sites){
        Colour y;for(int i=0;i<12;i++){
            int j=find(sites.begin(),sites.end(),p[sites[i]])-sites.begin();
            ck(j<12,"palette action");y[i]=x[j];
        }return y;
    };
    vector<P> gs(group.begin(),group.end());
    Colour seed{0,0,0,1,1,1,2,2,2,3,3,3};
    vector<Colour> colours;do{colours.push_back(seed);}while(next_permutation(seed.begin(),seed.end()));
    ck(colours.size()==369600,"palette count");
    map<Colour,int> index;for(int i=0;i<int(colours.size());i++)index.emplace(colours[i],i);
    vector<bool> visited(colours.size());map<int,L> distribution;
    int orbits=0,maxFirst=0;
    for(int i=0;i<int(colours.size());i++)if(!visited[i]){
        vector<int> orbit{i};visited[i]=true;
        for(size_t j=0;j<orbit.size();j++)for(P g:generators){
            int k=index.at(act(colours[orbit[j]],g,A));
            if(!visited[k]){visited[k]=true;orbit.push_back(k);}
        }
        vector<P> stab;
        for(P g:gs)if(act(colours[i],g,A)==colours[i])stab.push_back(g);
        ck(stab.size()*orbit.size()==group.size(),"orbit stabilizer");
        maxFirst=max(maxFirst,int(stab.size()));orbits++;
        // Precompute each stabilizer's second-palette permutation.
        vector<Colour> perm;
        for(P g:stab){
            Colour p;for(int j=0;j<12;j++){
                int k=find(Bset.begin(),Bset.end(),g[Bset[j]])-Bset.begin();
                ck(k<12,"second palette");p[j]=k;
            }perm.push_back(p);
        }
        for(auto c:colours){
            int n=0;
            for(auto p:perm){
                bool ok=true;for(int j=0;j<12;j++)if(c[j]!=c[p[j]]){ok=false;break;}
                n+=ok;
            }
            ck(n>0,"identity");distribution[n]+=orbit.size();
        }
    }
    L mass=0,weighted=0;for(auto [n,k]:distribution){mass+=k;weighted+=n*k;}
    ck(mass==L(369600)*369600,"mass");
    cout<<"palette_orbits "<<orbits<<" max_first_stabilizer "<<maxFirst<<" mass "<<mass
        <<" weighted "<<weighted<<endl;
    for(auto [n,k]:distribution)cout<<"count "<<n<<" "<<k<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
