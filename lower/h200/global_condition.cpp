// Count normal solutions of a projected problem. This is a family ranking,
// never a proof of distance or a reason to omit an unsolved family.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <map>
#include <stdexcept>
#include <vector>
#include <unordered_map>
using namespace std;
using U=uint64_t;
using I=__int128_t;
using B=uint8_t;
using Edge=array<B,12>;
using Perm=array<B,60>;
using Tags=array<B,96>;
using Row=array<U,96>;
constexpr int N=416888;
void ck(bool x,const char *why){if(!x)throw runtime_error(why);}
template<class T> void read(T& v){cin.read((char*)v.data(),sizeof(v));ck(bool(cin),"input");}
string dec(I x){
    ck(x>=0,"nonnegative count");
    string s;do{s+=char(48+x%10);x/=10;}while(x);
    reverse(s.begin(),s.end());return s;
}
U pack(Edge e){U x=0;for(B b:e)x=x*16+b;return x;}
struct Map {Edge p;array<Edge,12> c;array<int,12> g;};
struct Arc {int to,tag;};
vector<Map> maps;
vector<Edge> edges;
vector<int> mass;
unordered_map<U,int> indexOf;
vector<array<Arc,32>> arcs;
vector<Tags> tags;
array<Perm,32> moves;
Perm root;
array<B,24> site;
array<B,8> color;
Arc canonical(Edge e,int m){
    Edge best;best.fill(12);int g=-1;
    for(const auto& a:maps){
        int z=e[a.p[0]];
        const auto& c=a.c[z];
        int j=1;
        while(j<12 && c[e[a.p[j]]]==best[j])++j;
        if(j<12 && c[e[a.p[j]]]<best[j]){
            for(;j<12;j++)best[j]=c[e[a.p[j]]];
            g=a.g[z];
        }
    }
    best[0]=0;
    ck(g>=0,"transport");
    return {indexOf.at(pack(best)),m*576+g};
}
void setup(const char *file,bool graph=true){
    read(root);read(site);read(color);
    for(int i=0;i<32;i++)read(moves[i]);
    map<Edge,Map> part;
    tags.resize(32*576);
    for(int g=0;g<576;g++){
        Perm p,c;read(p);read(c);
        Edge q,l;
        for(int i=0;i<12;i++){q[i]=p[i+24]-24;l[i]=c[i+24]-24;}
        int z=find(l.begin(),l.end(),0)-l.begin();
        ck(z<12,"colour");
        auto& a=part[q];a.p=q;a.c[z]=l;a.g[z]=g;
        for(int m=0;m<32;m++){
            auto& t=tags[m*576+g];
            for(int j=0;j<24;j++)for(int b=0;b<4;b++){
                int i=0;while(i<24 && moves[m][p[site[i]]]!=site[j])++i;
                ck(i<24,"site transport");
                int k=0;while(k<4 && color[(i/12)*4+k]!=c[color[(j/12)*4+b]])++k;
                ck(i<24 && k<4,"tag transport");t[j*4+b]=i*4+k;
            }
            auto check=t;sort(check.begin(),check.end());
            for(int i=0;i<96;i++)ck(check[i]==i,"tag not a permutation");
        }
    }
    for(auto& [p,a]:part){
        for(int i=0;i<12;i++)ck(a.c[i][i]==0,"edge normalizer");
        maps.push_back(a);
    }
    ck(maps.size()==48,"maps");
    ifstream in(file);
    string s;int h;
    indexOf.reserve(N);
    while(in>>s>>h){
        ck(s.size()==12 && h>0 && 576%h==0,"census");
        Edge e;
        for(int j=0;j<12;j++)e[j]=string("0123456789ab").find(s[j]);
        Edge tmp=e;sort(tmp.begin(),tmp.end());
        for(int j=0;j<12;j++)ck(tmp[j]==j,"edge permutation");
        ck(indexOf.emplace(pack(e),edges.size()).second,"duplicate");
        edges.push_back(e);mass.push_back(576/h);
    }
    ck(edges.size()==N && accumulate(mass.begin(),mass.end(),0)==239500800,"edge universe");
    if(!graph)return;
    arcs.resize(N);
    for(int i=0;i<N;i++){
        auto x=edges[i];
        for(int m=0;m<32;m++){
            Edge y;
            for(int k=0;k<12;k++)y[k]=x[moves[m][24+k]-24];
            arcs[i][m]=canonical(y,m);
        }
    }
    cerr<<"graph ready"<<endl;
}
void dump(const string& dir,int n,const vector<Row>& f,const vector<I>& v){
    ofstream out(dir+"/d"+to_string(n),ios::binary);
    for(int i=0;i<N;i++){
        U total=v[i];
        out.write((char*)&total,sizeof(total));
        out.write((char*)&f[i],sizeof(Row));
    }
    out.close();ck(bool(out),"write");
}
#ifndef GLOBAL_CONDITION_LIBRARY
int main(int argc,char** argv)try{
    ck(argc==3,"edges directory");
    setup(argv[1]);
    vector<vector<Row>> f(5,vector<Row>(N));
    vector<vector<I>> v(5,vector<I>(N));
    int rhs[5]={1,2,-3,-4,4};
    I prev=0,paths=0;
    for(int n=0;n<=23;n++){
        int a=n%5,b=(n+4)%5,c=(n+3)%5,d=(n+2)%5,e=(n+1)%5;
        I total=0,hi=0;
        for(int i=0;i<N;i++){
            const auto& u=arcs[i];
            I cnt=-2*v[b][i]-13*v[c][i]-12*v[d][i]+12*v[e][i];
            for(int m=0;m<16;m++){
                int j=u[m].to;
                cnt+=v[b][j]+v[c][j]-v[c][u[m+16].to];
            }
            int src=(i==0 && n<5)?rhs[n]:0;
            cnt+=src;
            ck(cnt>=0 && (cnt>>64)==0,"edge count overflow");
            total+=mass[i]*cnt;hi=max(hi,cnt);v[a][i]=cnt;
            Row& out=f[a][i];
            if(!cnt){out.fill(0);continue;}
            // Work modulo 2^64. Every exact output is nonnegative and
            // bounded by the scalar count checked above, so lifts uniquely.
            for(int j=0;j<96;j++)out[j]=12*(f[e][i][j]-f[d][i][j])-13*f[c][i][j]-2*f[b][i][j];
            for(int m=0;m<16;m++){
                int j=u[m].to;
                const auto& p=f[b][j];const auto& q=f[c][j];
                const auto& t=tags[u[m].tag];
                for(int k=0;k<96;k++)out[k]+=p[t[k]]+q[t[k]];
                const auto& r=f[c][u[m+16].to];const auto& t2=tags[u[m+16].tag];
                for(int k=0;k<96;k++)out[k]-=r[t2[k]];
            }
            if(src)for(int k=0;k<96;k++)if(root[site[k/4]]==color[4*(k/48)+k%4])out[k]+=src;
            for(int j=0;j<96;j+=4)
                ck(I(out[j])+out[j+1]+out[j+2]+out[j+3]==cnt,"tag sum");
        }
        I next=n==0?1:n==1?16:n==2?208:12*(paths+prev);
        prev=paths;paths=next;
        ck(total==12*paths,"normal path mass");
        cout<<n<<" "<<dec(total)<<" "<<dec(hi)<<endl;
        if(n==3||n==12||n==22||n==23)dump(argv[2],n,f[a],v[a]);
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
