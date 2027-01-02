// Symbolic coverage of edge permutations by images of a pinned-point subgroup.
// No FTO states or solving words are generated. A missing edge permutation is
// counted as an assignment avoiding all forbidden pairs.
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using P=array<uint8_t,12>;using L=uint64_t;
constexpr int N=12,ALL=(1<<N)-1;
struct Search {
    // allowed[a][b][c] is the domain mask for position c after a -> b.
    int allowed[N][N][N]{};
    int assigned[N];
    L nodes=0,even=0,odd=0,cap=2000000;bool complete=true,exist=false;
    chrono::steady_clock::time_point deadline;
    void visit(const array<int,N>& dom,int remaining,int parity) {
        if(!complete||(exist&&even))return;
        if(++nodes>cap){complete=false;return;}
        if((nodes&4095)==0&&chrono::steady_clock::now()>deadline){complete=false;return;}
        if(!remaining){(parity?odd:even)++;return;}
        int p=-1,best=13;
        for(int i=0;i<N;i++)if(remaining>>i&1){
            int n=__builtin_popcount(unsigned(dom[i]));
            if(!n)return;
            if(n<best){best=n;p=i;}
        }
        int mask=dom[p],rest=remaining^(1<<p);
        while(mask&&complete){
            int v=__builtin_ctz(unsigned(mask));mask&=mask-1;
            int flip=0;
            for(int i=0;i<N;i++)if(!(remaining>>i&1))
                flip^=(i<p&&assigned[i]>v)||(i>p&&assigned[i]<v);
            array<int,N> next=dom;
            for(int i=0;i<N;i++)if(rest>>i&1)next[i]&=allowed[p][v][i];
            assigned[p]=v;visit(next,rest,parity^flip);
        }
    }
};
int main(int argc,char**argv)try{
    if(argc!=2&&argc!=3)throw runtime_error("maps.bin [--cosets]");
    ifstream f(argv[1],ios::binary);if(!f)throw runtime_error("open");
    vector<pair<P,P>> maps;P p,c;
    while(f.read((char*)p.data(),N)){
        if(!f.read((char*)c.data(),N))throw runtime_error("truncated");
        P inv;for(int i=0;i<N;i++)inv[p[i]]=i;maps.emplace_back(inv,c);
    }
    if(maps.size()!=4608)throw runtime_error("dimensions");
    auto start=chrono::steady_clock::now(),deadline=start+chrono::seconds(60);
    if(argc==3){
        if(string(argv[2])!="--cosets")throw runtime_error("option");
        L tested=0,failed=0,unknown=0,cover=0,nodes=0;
        cout<<"{\"scope\":\"Symbolic edge-only coverage by all two-point source cosets. "
              "Each coset has 1,814,400 even source edges. No physical solutions are searched.\",\"covers\":[";
        for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)
        for(int u=0;u<N;u++)for(int v=0;v<N;v++)if(u!=v){
            if(chrono::steady_clock::now()>deadline)goto done;
            Search s;s.deadline=deadline;s.exist=true;s.cap=200000;
            for(int i=0;i<N;i++)for(int j=0;j<N;j++)for(int k=0;k<N;k++)
                s.allowed[i][j][k]=k==i?0:ALL^(1<<j);
            for(auto [ip,col]:maps){
                int i=ip[a],j=ip[b],x=col[u],y=col[v];
                s.allowed[i][x][j]&=~(1<<y);
                s.allowed[j][y][i]&=~(1<<x);
            }
            array<int,N> dom;dom.fill(ALL);s.visit(dom,ALL,0);
            tested++;nodes+=s.nodes;
            if(s.even)failed++;
            else if(!s.complete)unknown++;
            else{
                cout<<(cover?",":"")<<"["<<a<<","<<u<<","<<b<<","<<v<<"]";cover++;
            }
        }
        done:
        cout<<"],\"tested\":"<<tested<<",\"failed\":"<<failed<<",\"unknown\":"<<unknown
            <<",\"covers_count\":"<<cover<<",\"nodes\":"<<nodes<<",\"seconds\":"
            <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
        return 0;
    }
    cout<<"{\"scope\":\"Edge-only images of all even permutations fixing two source positions pointwise. "
          "No center, corner or move-cost certificate is implied.\",\"pairs\":[";
    bool first=true;
    for(int a=0;a<N;a++)for(int b=a+1;b<N;b++){
        Search s;s.deadline=deadline;
        for(int i=0;i<N;i++)for(int j=0;j<N;j++)for(int k=0;k<N;k++)
            s.allowed[i][j][k]=k==i?0:ALL^(1<<j);
        int distinct=0;
        // A match on both pinned points makes the target covered.
        for(auto [ip,col]:maps){
            int i=ip[a],j=ip[b],u=col[a],v=col[b];
            if(s.allowed[i][u][j]>>v&1)distinct++;
            s.allowed[i][u][j]&=~(1<<v);
            s.allowed[j][v][i]&=~(1<<u);
        }
        array<int,N> dom;dom.fill(ALL);s.visit(dom,ALL,0);
        cout<<(first?"":",")<<"{\"pins\":["<<a<<","<<b<<"],\"constraints\":"<<distinct
            <<",\"complete\":"<<(s.complete?"true":"false")<<",\"nodes\":"<<s.nodes;
        if(s.complete)cout<<",\"uncovered_even\":"<<s.even<<",\"uncovered_odd\":"<<s.odd;
        cout<<"}";first=false;
    }
    cout<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
