// Independent check of the companion six-turn ending exclusion.
// Use descending opposite pairs, sort exact permutations, and meet
// after five turns instead of four. No external lookup tables.
#define FRONTIER_ADAPTIVE_LIBRARY
#include "global_frontier_adaptive.cpp"
#include <set>
struct Ending : Census {
    static constexpr U K=1660;
    int axis[8]={0,1,2,2,3,3,1,0};
    bool allow[17][16]{};
    struct Entry { State action; U path; };
    vector<Entry> entries;
    vector<U> bucket=vector<U>(range);
    vector<array<L,8>> tail{array<L,8>{}};
    void enumerate(const State& s,int left,U path,int last){
        if(!left){entries.push_back({s,path});return;}
        for(int m=0;m<16;m++)if(allow[last][m]){
            State t;for(int j=0;j<60;j++)t[j]=s[moves[m][j]];
            enumerate(t,left-1,(path<<4)|m,m);
        }
    }
    void ending(U weak){
        for(int m=0;m<=16;m++)for(int n=0;n<16;n++){
            bool commute=true;
            for(int j=0;j<60;j++)commute&=moves[m][moves[n][j]]==moves[n][moves[m][j]];
            check(m==16||commute==(axis[m%8]==axis[n%8]),"axis");
            allow[m][n]=m==16||!commute||m%8>n%8;
        }
        set<U> targets;
        for(U g:spatial)targets.insert(sh[16][g]->apply(weak));
        check(targets.size()==6,"target mass");
        entries.reserve(5808384);
        enumerate(moves[16],6,0,16);
        check(entries.size()==5808384,"suffix count");
        sort(entries.begin(),entries.end(),[](const Entry& a,const Entry& b){return a.action<b.action;});
        U groups=0;
        for(U lo=0,hi;lo<entries.size();lo=hi){
            hi=lo+1;groups++;
            while(hi<entries.size()&&entries[lo].action==entries[hi].action)hi++;
            if(hi==lo+1)continue;
            U starts[4]{};
            for(U j=lo;j<hi;j++)starts[axis[(entries[j].path>>20)%8]]++;
            for(U end:targets){
                U q=end;
                for(int s=0;s<24;s+=4)
                    q=sh[((entries[lo].path>>s)&15)^8][0]->apply(q);
                for(int sixth=0;sixth<16;sixth++){
                    U hits=hi-lo-starts[axis[sixth%8]];
                    if(hits<2)continue;
                    U p=sh[sixth^8][0]->apply(q);
                    if(!bucket[p]){bucket[p]=tail.size();tail.push_back({});}
                    for(int fifth=0;fifth<8;fifth++)if(allow[fifth][sixth])
                        tail[bucket[p]][fifth]+=hits-1;
                }
            }
        }
        check(groups==5778072,"action groups");
        cerr<<groups<<" "<<tail.size()-1<<" "<<seconds()<<endl;
        vector<Entry>().swap(entries);
    }
    // Start after the unique first turn, then enumerate turns 2 to 5.
    template<int d> L forward(U p,int last){
        if constexpr(d==0)return tail[bucket[p]][last%8];
        else{
            L hits=0;
            for(int m=0;m<16;m++)
                if(d==4?axis[last%8]!=axis[m%8]:allow[last][m])
                    hits+=forward<d-1>(sh[m][0]->apply(p),m);
            return hits;
        }
    }
    void run(){
        groups();orbits(query(solved).second);
        ending(221079353);
        string h;
        ifstream rankFile("rank.tsv");check(bool(getline(rankFile,h)),"rank");
        U p,m,r,f,u,v,n,d,k;
        map<U,U> counts;
        while(rankFile>>p>>m>>r>>f>>u>>v>>n>>d>>k)
            check(counts.emplace(p,k).second&&k&&k>=n,"prefixes");
        check(counts.size()==4097,"prefix count");
        vector<U> order;vector<B> selected(rep.size());
        for(U j=1;j<=K;j++){
            string a,b,c,e;
            check(bool(cin>>k>>p>>a>>b>>c>>e)&&k==j,"axis row");
            U i=owner.at(p)>>6;
            check(rep[i]==p&&!selected[i]&&counts.count(p),"axis representative");
            selected[i]=1;order.push_back(i);
        }
        L sum=0,usable=0;
        for(U j=1;j<=K;j++){
            U i=order[j-1];L gain=0;
            for(int m=0;m<16;m++){
                U q=sh[m][0]->apply(rep[i]);
                if(selected[owner[q]>>6])continue;
                int adjacent=0;
                for(int t=0;t<16;t++)adjacent+=selected[owner[sh[t][0]->apply(q)]>>6];
                check(adjacent>0,"lost origin");
                if(adjacent==1){gain+=forward<4>(q,m);usable++;}
            }
            __uint128_t next=__uint128_t(gain)*weight[i]*counts.at(rep[i])+sum;
            check(next<=~L(0),"ending overflow");
            sum=L(next);
            if(j>=1632)cout<<j<<" "<<sum<<" "<<usable<<endl;
        }
    }
};
int main()try{init();Ending b;b.run();}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
