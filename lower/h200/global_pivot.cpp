// Test actual archived solutions against the 14+9 schedule. Complete
// replay on 60 sites, projection only for choosing the detour.
#define FTO_TRACE_ONLY
#include "global_inverse.cpp"
#include <numeric>
#include <sstream>
#include <set>
using namespace std;
static constexpr unsigned NE=416888;
static array<B,12> renameEdge[12];
static int byRank[19958400]; // 11! / 2
static vector<Edge> edges;
static int invId[NE],distTo[NE];
static long long forced[NE];
static int rankOf(const Edge& e){
    auto& a=renameEdge[e[0]-24];
    unsigned rank=0,seen=1;
    for(int j=1;j<10;j++){
        unsigned v=a[e[j]-24];
        rank=rank*(12-j)+v-__builtin_popcount(seen&((1u<<v)-1));
        seen|=1u<<v;
    }
    return rank;
}
static int id(const Edge& e){return byRank[rankOf(e)];}
static Edge stepEdge(const Edge& e,int m){
    Edge y;
    for(int j=0;j<12;j++)y[j]=e[moves[m][24+j]-24];
    return y;
}
static uint64_t hashIndex(uint64_t x){
    x+=0x9e3779b97f4a7c15ULL;
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}
static int setup(const string& path,int sample,bool repair){
    set<B> origins;
    for(const auto& g:group){
        bool pure=true;
        for(int j=0;j<60;j++)pure&=g.p[j]==j;
        if(!pure)continue;
        for(B j=0;j<12;j++)if(g.c[j+24]==24){
            check(origins.insert(j).second,"duplicate origin");
            for(int k=0;k<12;k++)renameEdge[j][k]=g.c[k+24]-24;
        }
    }
    check(origins.size()==12,"frame count");
    fill(begin(byRank),end(byRank),-1);
    ifstream in(path);
    string line,raw;
    while(getline(in,line)){
        istringstream row(line);
        row>>raw;
        Edge e=readhex<12>(raw);
        for(auto& x:e){check(x<12,"edge digit");x+=24;}
        Edge t=e;sort(t.begin(),t.end());
        for(int k=0;k<12;k++)check(t[k]==k+24,"permutation");
        int n=edges.size();
        check(n<int(NE)&&(!n||edges.back()<e),"edge order");
        edges.push_back(e);
        for(int g=0;g<G;g++){
            if(group[g].c[e[group[g].p[24]-24]]!=24)continue;
            Edge z=transformRow(e,g);
            check(e<=z,"noncanonical");
            int& x=byRank[rankOf(z)];
            check(x<0||x==n,"edge overlap");
            x=n;
        }
    }
    check(edges.size()==NE&&find(begin(byRank),end(byRank),-1)==end(byRank),"edge partition");
    vector<int> weight(NE),pool;
    for(int i:byRank)weight[i]++;
    for(int i=0;i<int(NE);i++){
        Edge p;
        for(int j=0;j<12;j++)p[edges[i][j]-24]=24+j;
        invId[i]=id(p);
        if(i<invId[i]&&weight[i]==48)pool.push_back(i);
    }
    for(int i=0;i<int(NE);i++)check(invId[invId[i]]==i,"inverse");
    if(sample==0)return 0;
    sort(pool.begin(),pool.end(),[](int i,int j){return hashIndex(i)<hashIndex(j);});
    check(sample>0&&sample<=int(pool.size()),"pair count");
    if(repair){
        // Keep a deterministic prefix. Replace low-priority pairs by
        // choosing a free inverse pair within two steps of each hole.
        vector<array<int,16>> graph(NE);
        for(int i=0;i<int(NE);i++)for(int m=0;m<16;m++)
            graph[i][m]=id(stepEdge(edges[i],m));
        vector<bool> seen(NE),kept(NE);
        vector<int> plan;
        auto add=[&](int j){
            check(j<invId[j]&&weight[j]==48&&!kept[j],"not a fresh free pair");
            kept[j]=true;
            plan.push_back(j);
            for(auto v:{j,invId[j]}){
                seen[v]=true;
                for(int u:graph[v]){
                    seen[u]=true;
                    for(int t:graph[u])seen[t]=true;
                }
            }
        };
        for(int j=0;j<sample-1024;j++)add(pool[j]);
        vector<vector<int>> options(NE);
        for(int i=0;i<int(NE);i++)if(!seen[i]){
            auto take=[&](int u){
                if(weight[u]==48&&invId[u]!=u)options[i].push_back(min(u,invId[u]));
            };
            take(i);
            for(int j:graph[i]){
                take(j);for(int t:graph[j])take(t);
            }
            auto& s=options[i];
            sort(s.begin(),s.end());s.erase(unique(s.begin(),s.end()),s.end());
        }
        vector<int> count(NE);
        while(true){
            fill(count.begin(),count.end(),0);
            for(int i=0;i<int(NE);i++)if(!seen[i])
                for(int u:options[i])count[u]++;
            int v=max_element(count.begin(),count.end())-count.begin();
            if(!count[v])break;
            add(v);
        }
        cout<<"free_repair "<<plan.size()<<" "<<std::count(seen.begin(),seen.end(),false)<<endl;
        for(int i=0;i<int(NE);i++)if(!seen[i]){
            int j=min(i,invId[i]);
            check(options[i].empty()&&!kept[j],"avoidable special edge");
            cout<<"exception "<<i<<" "<<j<<" "<<invId[j]<<" "<<weight[j]<<endl;
            kept[j]=true;plan.push_back(j);
            for(int v:{j,invId[j]}){
                seen[v]=true;
                for(int u:graph[v]){
                    seen[u]=true;
                    for(int t:graph[u])seen[t]=true;
                }
            }
        }
        check(plan.size()<=size_t(sample),"sample limit");
        sample=plan.size();
        cout<<"pairs "<<sample<<endl;
        pool.swap(plan);
    }
    fill(begin(distTo),end(distTo),-1);
    vector<int> q;
    ofstream chosen("selected.txt");
    for(int i=0;i<sample;i++){
        int j=pool[i];
        for(B t:edges[j])chosen<<'0'<<"0123456789ab"[t-24];
        chosen<<'\n';
        for(int x:{j,invId[j]})if(distTo[x]<0){distTo[x]=0;q.push_back(x);}
    }
    chosen.close();check(bool(chosen),"write sample");
    for(size_t i=0;i<q.size();i++){
        int a=q[i];
        for(int m=0;m<16;m++){
            int b=id(stepEdge(edges[a],m));
            if(distTo[b]<0){q.push_back(b);distTo[b]=distTo[a]+1;}
        }
    }
    check(q.size()==NE,"incomplete edge sphere");
    vector<int> hist(distTo[q.back()]+1);
    if(repair)check(hist.size()<=3,"non-cover");
    for(int d:distTo)hist[d]++;
    cout<<"edge_distance";
    for(int n:hist)cout<<' '<<n;
    cout<<endl;
    return sample;
}
#ifndef FTO_PIVOT_LIBRARY
static L hist[24][5];
static B assess(const Body& b,int i,const string& w){
    int len=w=="-"?0:w.size();
    check(len<=23,"start length");
    Row x,y;
    copy(b.begin(),b.end(),x.begin()+24);
    copy(corners[i].begin(),corners[i].end(),x.begin());
    Edge e[11];copy_n(b.begin(),12,e[0].begin());
    int path[23];
    for(int j=0;j<len;j++){
        auto c=w[j];
        check((c>='0'&&c<='9')||(c>='a'&&c<='f'),"move digit");
        int m=path[j]=(c>='a'?c-'a'+10:c-'0');
        for(int p=0;p<60;p++)y[p]=x[moves[m][p]];
        x=y;
        if(j<10)copy_n(x.begin()+24,12,e[j+1].begin());
    }
    check(find(begin(frames),end(frames),x)!=end(frames),"replay");
    B bits=0;
    for(int j=max(0,len-14);j<=min(len,9);j++){
        int spare=min(9-j,14-(len-j));
        int a=id(e[j]);
        if(distTo[a]==0)bits|=1;
        if(distTo[a]<=spare)bits|=2;
        bool swap=j>0&&j<len&&commutes[path[j-1]][path[j]];
        if(swap&&distTo[id(stepEdge(e[j-1],path[j]))]<=spare)bits|=4;
        // One spare move suffices to replace a turn by two inverse turns.
        if(j<len&&j<9&&distTo[id(stepEdge(e[j],path[j]^8))]<=min(8-j,14-len+j))bits|=8;
        if(len==23&&!swap)forced[min(a,invId[a])]++;
    }
    if(bits&2)bits|=4;
    if(bits&4)bits|=8;
    ++hist[len][0];
    for(int k=0;k<4;k++)hist[len][k+1]+=bool(bits&(1<<k));
    return bits;
}
int main(int argc,char** argv){
    check(argc==3||(argc==4&&string(argv[3])=="repair"),"edge list and pair count");model();
    int chosenCount=setup(argv[1],stoi(argv[2]),argc==4);
    check(chosenCount>0,"empty pivot sample");
    ifstream in("complete.txt");
    string tag,text,w;
    Count total,hit[4];
    set<Body> seen;
    for(int j=0;j<1448;j++){
        check(bool(in>>tag>>text)&&tag=="FTO1","header");
        Body b=readhex<36>(text);
        auto [key,g]=canon(b);
        check(seen.insert(key).second,"repeated body");
        Mask flags{};
        for(int i=0;i<N;i++){
            check(bool(in>>w),"solution");
            flags[act[g][i]]=16|assess(b,i,w);
        }
        auto h=stabilizer(key);
        closeMask(flags,h);total.add(flags,h,16);
        for(int k=0;k<4;k++)hit[k].add(flags,h,1<<k);
    }
    check(!(in>>tag),"unexpected ledger");
    total.print("base");
    for(int j=0;j<4;j++)hit[j].print(j==0?"direct":j==1?"detour":j==2?"commute":"triangle");
    for(int l=0;l<=23;l++)if(hist[l][0]){
        if(argc==4&&l<=19)check(hist[l][0]==hist[l][2],"short path missed");
        cout<<"length "<<l;
        for(auto n:hist[l])cout<<' '<<n;
        cout<<"\n";
    }
    sort(begin(forced),end(forced),greater<long long>());
    cout<<"single_cut "<<count_if(begin(forced),end(forced),[](L n){return n>0;})<<" "
        <<accumulate(begin(forced),end(forced),0LL)<<" "
        <<accumulate(begin(forced),begin(forced)+chosenCount,0LL)<<endl;
}
#endif
