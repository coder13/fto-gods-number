// One-turn covering of every edge orbit by inverse pairs. No solver results
// are credited here. Compile with C++17 and feed the model on stdin.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <queue>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Edge=array<int,12>;
using Row=array<int,17>;
constexpr int N=416888;
Edge pos[48],col[48][12],turn[16];

void ensure(bool b){if(!b)throw runtime_error("edge certificate");}
void read(Edge& a){
    for(auto& v:a)ensure(bool(cin>>v));
    Edge b=a;sort(b.begin(),b.end());
    for(int i=0;i<12;i++)ensure(b[i]==i);
}
Edge canonical(const Edge& x){
    Edge best;best.fill(12);
    for(int g=0;g<48;g++){
        auto& p=pos[g]; auto& c=col[g][x[p[0]]];
        int j=0;
        while(j<12&&c[x[p[j]]]==best[j])j++;
        if(j<12&&c[x[p[j]]]<best[j])
            for(;j<12;j++)best[j]=c[x[p[j]]];
    }
    return best;
}
Edge parse(string s){
    ensure(s.size()==24);
    Edge e{};
    for(int i=0;i<12;i++)e[i]=stoi(s.substr(2*i,2),nullptr,16);
    Edge t=e;sort(t.begin(),t.end());
    for(int i=0;i<12;i++)ensure(t[i]==i);
    return e;
}
long long key(const Edge& e){
    long long x=0;
    for(int v:e)x=x*16+v;
    return x;
}
struct Entry{int at,n;};
#ifndef FTO_EDGE_LIBRARY
int main(int argc,char** argv){
    ensure(argc==3);
    for(int h=0;h<48;h++){
        read(pos[h]);
        for(int j=0;j<12;j++){read(col[h][j]);ensure(col[h][j][j]==0);}
    }
    for(auto& m:turn)read(m);
    vector<Edge> rep;
    vector<string> labels;
    vector<int> inv;
    unordered_map<long long,int> idx;
    idx.reserve(N);
    string line,a,b;
    ifstream data(argv[1]);
    while(getline(data,line)){
        istringstream f(line);ensure(bool(f>>a>>b));
        Edge e=parse(a);
        ensure(canonical(e)==e&&idx.emplace(key(e),int(rep.size())).second);
        rep.push_back(e);labels.push_back(a);
    }
    ensure(rep.size()==N);
    for(int i=0;i<N;i++){
        Edge v;
        for(int k=0;k<12;k++)v[rep[i][k]]=k;
        inv.push_back(idx.at(key(canonical(v))));
    }
    vector<Row> adj(N);
    vector<vector<Entry>> covers(N);
    for(int i=0;i<N;i++){
        ensure(inv[inv[i]]==i);
        Row& r=adj[i];
        r[0]=i;
        for(int m=0;m<16;m++){
            Edge y;
            for(int k=0;k<12;k++)y[k]=rep[i][turn[m][k]];
            r[1+m]=idx.at(key(canonical(y)));
        }
        Row ids;
        transform(r.begin(),r.end(),ids.begin(),[&](int j){return min(j,inv[j]);});
        sort(ids.begin(),ids.end());
        for(int k=0;k<17;){
            int t=k+1;
            while(t<17&&ids[t]==ids[k])t++;
            covers[ids[k]].push_back({i,t-k});
            k=t;
        }
    }
    for(int i=0;i<N;i++)for(int j:adj[i])
        ensure(find(adj[j].begin(),adj[j].end(),i)!=adj[j].end());
    vector<bool> prior(N);
    for(int need:{1,2,3,4}){
        vector<int> gain(N),have(N),order;
        vector<bool> chosen=prior;
        priority_queue<pair<int,int>> queue;
        for(int j=0;j<N;j++)if(j<=inv[j]){
            if(chosen[j]){
                for(auto [i,n]:covers[j])have[i]+=n;
                continue;
            }
            for(auto [i,n]:covers[j])gain[j]+=min(need,n);
            queue.emplace(gain[j],-j);
        }
        // Lazy greedy multicover. Each new gain is bounded above by
        // its previous value. Recheck before accepting a choice.
        while(!queue.empty()){
            auto [g,j]=queue.top();queue.pop();j=-j;
            int exact=0;
            for(auto [i,n]:covers[j])exact+=min(max(0,need-have[i]),n);
            if(!exact)continue;
            if(exact<g){queue.emplace(exact,-j);continue;}
            ensure(exact==g&&!chosen[j]);chosen[j]=true;order.push_back(j);
            for(auto [i,n]:covers[j])have[i]+=n;
        }
        for(auto it=order.rbegin();it!=order.rend();it++){
            int j=*it;
            if(all_of(covers[j].begin(),covers[j].end(),[&](Entry e){
                return have[e.at]-e.n>=need;
            })){
                chosen[j]=false;
                for(auto [i,n]:covers[j])have[i]-=n;
            }
        }
        prior=chosen;
        ofstream out(string(argv[2])+"/pairs"+to_string(need)+".txt");
        int total=0,both=0;
        for(int j=0;j<N;j++)if(chosen[j]){
            out<<labels[j]<<'\n';++total;both+=1+(inv[j]!=j);
        }
        out.close();ensure(bool(out));
        array<int,18> hist{};
        for(int i=0;i<N;i++){
            int got=0;
            for(int j:adj[i])got+=chosen[min(j,inv[j])];
            ensure(got==have[i]&&got>=need);++hist[got];
        }
        cout<<need<<' '<<total<<' '<<both;
        for(auto n:hist)cout<<' '<<n;
        cout<<endl;
    }
}
#endif
