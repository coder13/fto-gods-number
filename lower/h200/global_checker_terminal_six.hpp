// Full labelled keys, sorted so no hash equality is used as a proof.
#include <unordered_map>
#include "global_checker_terminal_pair.hpp"
struct Record {State key;array<unsigned char,12> edge;unsigned char first,d;unsigned short corner;};
vector<vector<Arrival>> six;
void buildSix(int depth){
    using Corner=string;
    unordered_map<Corner,State> core;
    vector<State> trit(20736);
    array<array<int,3>,4> triples;
    auto read=[](){State x;for(auto &a:x){int v;cin>>v;assert(cin&&v>=0&&v<60);a=v;}return x;};
    for(int i=0;i<11520;i++){
        State q=read();string key(24,' ');
        for(int j=0;j<24;j++)key[q[j]]=char(j);
        core.emplace(key,q);
    }
    assert(core.size()==11520);
    for(int a=0;a<4;a++){
        int n=0;
        for(int j=24;j<36;j++)if(block[a][2*bside][j]!=j)triples[a][n++]=j;
        assert(n==3);
    }
    auto code=[&](const State& p,bool table){
        int k=0;
        for(auto &t:triples){
            int i=table?p[t[0]]:*min_element(t.begin(),t.end(),[&](int x,int y){return p[x]<p[y];});
            k=k*12+i-24;
        }
        return k;
    };
    for(int i=0;i<81;i++){
        auto p=read();int k=code(p,true);
        assert(!trit[k][24]);trit[k]=p;
    }
    unordered_map<string,unsigned short> ids;
    for(auto &it:core)ids.emplace(it.first,ids.size());
    if(depth==6&&PairTail::enabled)PairTail::init(ids);
    vector<Record> entries;entries.reserve(3000000);
    auto mul60=[](const State& x,const State& y){State z;for(int j=0;j<60;j++)z[j]=x[y[j]];return z;};
    auto visit=[&](auto&& self,const State& p,int d,int first,int last)->void{
        for(int a=0;a<4;a++)if(a!=last)for(int m=0;m<8;m++){
            int n=d+1+(m>=4);
            if(n>depth)continue;
            int f=d?first:a;
            State q=mul60(p,block[a][m]);
            if(m/2==1-bside){
                auto &c=core.at(string((const char*)q.data(),24));
                auto &t=trit[code(q,false)];assert(t[24]);
                Record r;r.corner=ids.at(string((const char*)q.data(),24));r.first=f;r.d=n;
                r.key=mul60(mul60(q,c),t);
                for(int j=0;j<12;j++)r.edge[j]=q[24+j]-24;
                entries.push_back(r);
            }
            if(n<depth)self(self,q,n,f,a);
        }
    };
    State id;iota(id.begin(),id.end(),0);visit(visit,id,0,-1,-1);
    sort(entries.begin(),entries.end(),[](auto &x,auto &y){return x.key<y.key;});
    for(size_t i=0,j;i<entries.size();i=j){
        j=i+1;while(j<entries.size()&&entries[i].key==entries[j].key)j++;
        if(j==i+1)continue;
        six.emplace_back();
        for(size_t k=i;k<j;k++){
            auto &r=entries[k];Row e;copy(r.edge.begin(),r.edge.end(),e.begin());
            six.back().push_back({r.first,r.d,invertEdge(e),r.corner});
        }
    }
    cout<<"depth "<<depth<<" records "<<entries.size()<<" groups "<<six.size()<<endl;
}
