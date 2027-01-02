// Three short B actions determine the fourth up to a palette stabilizer.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
#include <cstdlib>
using namespace std;
using P=array<unsigned char,12>;
P id,m[16],start,goal;
void check(bool b){if(!b)abort();}
P mul(P x,P y){P z;for(int i=0;i<12;i++)z[i]=x[y[i]];return z;}
P inv(P a){P b;for(int i=0;i<12;i++)b[a[i]]=i;return b;}
void readp(P& p){for(auto& a:p){int x;check(bool(cin>>x));a=x;}}
int code(P p){int k=0;for(auto x:p)k=4*k+x;return k;}
struct Index{unsigned short row,g;};
vector<Index> label(1<<24);
vector<vector<int>> stabilizer(1);
vector<P> core={id},back;
map<P,int> rankof;
int b[8],turn[4],t[5],block[5],choice[5],limit,job,last;
struct Node{unsigned char d,step,ban;int parent;};
Node nodes[933120];
vector<int> pool[81][5];
long long probes=0,found=0,products=0;
int dist(int);
using Key=array<int,5>;
vector<Key> got,expected;
long long bruteCount=0,bruteHits=0;
void brute(P x,int i,int budget,Key path){
    if(i>last){
        bruteCount++;
        if(x==goal)expected.push_back(path);
        return;
    }
    for(int k:pool[t[i]][block[i]]){
        if(dist(k)>budget)break;
        if(last==4&&i==0&&dist(k)<3)continue;
        P z=mul(x,core[k/81]);path[i]=k;
        if(i<last)z=mul(z,m[turn[i]]);
        brute(z,i+1,budget-dist(k),path);
    }
}
void setup(){
    iota(id.begin(),id.end(),0);core[0]=id;rankof[id]=0;
    for(auto& i:b)cin>>i;
    for(auto& p:m)readp(p);
    int edge[81][8];for(auto& r:edge)for(int& k:r)cin>>k;
    vector<array<int,8>> arc;
    for(size_t i=0;i<core.size();i++){
        array<int,8> row;
        for(int j=0;j<8;j++){
            P v=mul(core[i],m[b[j]]);
            auto r=rankof.emplace(v,core.size());
            if(r.second)core.push_back(v);
            row[j]=r.first->second;
        }
        arc.push_back(row);back.push_back(inv(core[i]));
    }
    check(core.size()==11520);
    vector<int> q={0};nodes[0].d=1;
    for(size_t i=0;i<q.size();i++){
        int x=q[i],a=x/81,e=x%81;
        for(int j=0;j<8;j++){
            int v=81*arc[a][j]+edge[e][j];
            if(!nodes[v].d){
                nodes[v]={(unsigned char)(nodes[x].d+1),(unsigned char)b[j],0,x};
                q.push_back(v);
            }
            if(nodes[v].d<nodes[x].d)nodes[x].ban|=1<<(j/2);
        }
        for(int k=0;k<5;k++)if(!(nodes[x].ban>>k&1))pool[e][k].push_back(x);
    }
    check(q.size()==933120);
    P seed={0,0,0,1,1,1,2,2,2,3,3,3};
    int count=0;
    do{
        if(label[code(seed)].row)continue;
        unsigned short j=stabilizer.size();
        stabilizer.emplace_back();
        for(unsigned short g=0;g<core.size();g++){
            P v=mul(seed,core[g]);auto& r=label[code(v)];
            if(!r.row){r={j,g};count++;}
            if(v==seed)stabilizer[j].push_back(g);
        }
    }while(next_permutation(seed.begin(),seed.end()));
    check(count==369600&&stabilizer.size()==67);
}
string word(int x){
    string s;
    while(x){s+="0123456789abcdef"[nodes[x].step];x=nodes[x].parent;}
    reverse(s.begin(),s.end());return s;
}
int dist(int x){return nodes[x].d-1;}
vector<P> panel;
bool reversePanel=false;
array<P,9> starts;
void join(int missing,int lo,int hi){
    probes++;
    P l=reversePanel?id:start,perm=id;
    for(int i=0;i<missing;i++)l=mul(mul(l,core[choice[i]/81]),m[turn[i]]);
    for(int i=last;i>missing;i--)perm=mul(mul(perm,back[choice[i]/81]),m[turn[i-1]^8]);
    P left=l;
    auto u=label[reversePanel?0:code(l)];
    for(size_t j=0;j<panel.size();j++){
    if(reversePanel){l=mul(starts[j],left);u=label[code(l)];}
    P r=mul(panel[j],perm);
    auto v=label[code(r)];
    if(u.row!=v.row)continue;
    check(u.row);
    for(int s:stabilizer[u.row]){
        P p=mul(mul(back[u.g],core[s]),core[v.g]);
        int x=81*rankof.at(p)+t[missing];
        if(dist(x)<lo||dist(x)>hi||(nodes[x].ban>>block[missing]&1))continue;
        check(mul(l,p)==r);choice[missing]=x;found++;got.push_back({choice[0],choice[1],choice[2],choice[3],choice[4]});
        if(panel.size()>1)cout<<j<<" ";
        cout<<job<<" ";
        for(int i=0;i<=last;i++){
            cout<<word(choice[i]);if(i<last)cout<<"0123456789abcdef"[turn[i]];
        }
        cout<<"\n";
    }
    }
}
void walk(int missing,int i,int lo,int remain){
    if(i>last){
        const auto& p=pool[t[missing]][block[missing]];
        auto lower=[&](int d){return lower_bound(p.begin(),p.end(),d,[](int x,int v){return dist(x)<v;});};
        if(last==4&&missing==0)lo=max(lo,3);
        if(lo>remain)return;
        auto n=lower(remain+1)-lower(lo);
        if(n){products+=n;join(missing,lo,remain);}
        return;
    }
    if(i==missing){walk(missing,i+1,lo,remain);return;}
    for(int x:pool[t[i]][block[i]]){
        if(last==4&&i==0&&dist(x)<3)continue;
        int d=dist(x),need=max(lo,d+(i<missing));
        if(d+need>remain)break;
        choice[i]=x;walk(missing,i+1,need,remain-d);
    }
}
int main(int argc,char** argv){
    auto startTime=chrono::steady_clock::now();
    reversePanel=argc==2 && string(argv[1])=="--reverse-panel";
    bool multi=reversePanel || argc==2 && string(argv[1])=="--panel";
    setup();readp(goal);panel.push_back(goal);
    if(multi)for(int i=0;i<8;i++){P x;readp(x);panel.push_back(x);}
    auto ready=chrono::steady_clock::now();
    while(cin>>job>>limit>>last){
        check(last>=0&&last<=4);
        fill(begin(choice),end(choice),0);
        block[last]=4;
        readp(start);if(reversePanel){starts[0]=start;for(int i=1;i<9;i++)readp(starts[i]);}for(int i=0;i<last;i++)cin>>turn[i];
        for(int i=0;i<last;i++)cin>>block[i];
        for(int i=0;i<=last;i++)cin>>t[i];
        long long before=products;
        got.clear();
        for(int i=0;i<=last;i++)walk(i,0,0,limit);
        if(argc>1 && !multi && bruteCount<5000000 && products-before<=1000000){
            auto old=bruteCount;
            expected.clear();brute(start,0,limit,{});
            sort(got.begin(),got.end());sort(expected.begin(),expected.end());
            check(got==expected && bruteCount-old==products-before);
            bruteHits+=expected.size();
        }
    }
    if(multi)cerr<<chrono::duration<double>(ready-startTime).count()<<" "<<chrono::duration<double>(chrono::steady_clock::now()-ready).count()<<" ";
    cerr<<products<<" "<<probes<<" "<<found<<" "<<bruteCount<<" "<<bruteHits<<"\n";
    return 0;
}
