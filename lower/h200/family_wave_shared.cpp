// Identify shared corner queries without inspecting any supplied solution.
#define FTO_TRACE_ONLY
#include "global_inverse.cpp"
#include <chrono>
#include <map>
#include <set>
#include <sstream>
#include <tuple>
using namespace std;
struct Link {int to; B m; U g;};
using Path=vector<Link>;
struct Group {
    Body body;
    vector<U> stab,missing;
    vector<Link> next;
    map<int,Path> routes;
    int split;
};
static vector<Group> groups;
static map<Body,int> ids;
static int priorCount;
static string key(const Body& b){
    string out;
    for(B i:b){out+="0123456789abcdef"[i/16];out+="0123456789abcdef"[i%16];}
    return out;
}
static void readRows(const char* file,bool done){
    ifstream f(file);check(bool(f),"source list");
    string line,k;
    while(getline(f,line)){
        istringstream in(line);
        int h;
        check(bool(in>>k>>h),"row header");
        Body b=readhex<36>(k);
        check(canon(b).first==b&&ids.emplace(b,groups.size()).second,"body");
        Group r;r.body=b;r.stab=stabilizer(b);
        check(int(r.stab.size())==h,"stab");
        r.split=-1;
        if(!done){
            int total;
            check(bool(in>>total>>r.split)&&(r.split==0||r.split==1),"split");
            set<U> all;
            U x;
            while(in>>x){
                check(x<N&&!all.count(x),"index");
                r.missing.push_back(x);
                for(U g:r.stab){
                    check(act[g][x]>=x,"representative");
                    all.insert(act[g][x]);
                }
            }
            check(in.eof()&&int(all.size())==total&&total>0,"gap mask");
        }
        groups.push_back(std::move(r));
    }
}
static void connect(){
    for(auto& r:groups)for(B m=0;m<16;m++){
        auto [b,g]=canon(moved(r.body,m));
        auto it=ids.find(b);
        if(it!=ids.end()&&it->second<priorCount)r.next.push_back({it->second,m,g});
    }
    // Keep one shortest route per ancestor, through known bodies only.
    for(int i=priorCount;i<int(groups.size());i++){
        auto& r=groups[i];
        vector<int> todo{i};
        for(size_t j=0;j<todo.size();j++){
            int x=todo[j];
            Path path=x==i?Path{}:r.routes.at(x);
            if(path.size()>=3)continue;
            for(auto l:groups[x].next){
                if(r.routes.count(l.to))continue;
                path.push_back(l);
                r.routes.emplace(l.to,path);todo.push_back(l.to);
                path.pop_back();
            }
        }
    }
}
static U project(U i,const Path& p){
    for(auto a:p)i=act[a.g][turns[a.m][i]];
    U j=i;
    for(U h:groups[p.back().to].stab)j=min(j,act[h][i]);
    return j;
}
struct Task {
    int n=0,rows=0;
    set<U> ids;
    void add(const Group& r,const Path& p){
        n++;rows+=int(r.missing.size());
        for(U i:r.missing)ids.insert(project(i,p));
    }
};
static void evaluate(int depth){
    map<int,Task> train;
    for(auto& r:groups)if(r.split==0)
        for(auto& [id,p]:r.routes)if(int(p.size())<=depth)train[id].add(r,p);
    int best=-1;
    for(auto& [id,t]:train){
        if(t.n<2)continue;
        if(best<0||t.n*train.at(best).ids.size()>train.at(best).n*t.ids.size()||
           (t.n*train.at(best).ids.size()==train.at(best).n*t.ids.size()&&t.n>train.at(best).n))best=id;
    }
    if(best<0)return;
    auto& top=train.at(best);
    Task test;int known=0;
    for(auto& r:groups)if(r.split==1&&r.routes.count(best)){
        auto& p=r.routes.at(best);
        if(int(p.size())>depth)continue;
        test.add(r,p);
        bool fits=true;
        for(U i:r.missing)fits&=top.ids.count(project(i,p))!=0;
        known+=fits;
        cout<<"route\t"<<depth<<"\t"<<key(r.body);
        for(auto a:p)cout<<"\t"<<int(a.m)<<","<<a.g;
        cout<<"\n";
    }
    cout<<"pivot\t"<<depth<<"\t"<<key(groups[best].body)<<"\t"<<top.n<<"\t"<<top.rows
        <<"\t"<<top.ids.size()<<"\t"<<test.n<<"\t"<<test.rows<<"\t"<<test.ids.size()
        <<"\t"<<known;
    for(U i:top.ids)cout<<"\t"<<i;
    cout<<"\n";
}
int main(int argc,char**argv)try{
    check(argc==3,"completed split-gaps");
    auto t=chrono::steady_clock::now();
    model();readRows(argv[1],true);priorCount=groups.size();
    readRows(argv[2],false);connect();
    for(int d=1;d<=3;d++)evaluate(d);
    cerr<<"seconds "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
