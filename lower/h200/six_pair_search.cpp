// Positive-only search in the inversion-fixed subgroup.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <cstring>
using namespace std;
using U=uint32_t;using L=uint64_t;using Row=array<unsigned char,60>;
struct Target {L key;U id,action;};
constexpr int N=1<<21;
vector<Target> table(N);
array<Row,576> posi,col;
Row readrow(){
    Row r;
    for(auto& a:r){int i;if(!(cin>>i)||i<0||i>=60) abort();a=i;}
    return r;
}
L hashrow(const Row& r){
    L h=0;
    for(int i=0;i<56;i+=8){
        L x;memcpy(&x,&r[i],8);h=(h^x)*0x9e3779b97f4a7c15ULL;
    }
    U y;memcpy(&y,&r[56],4);
    h=(h^y)*0xa0761d6478bd642fULL;
    return (h^(h>>31))|1;
}
Row mix(const Row& x,int g){
    Row r;
    for(int i=0;i<60;i++)r[i]=col[g][x[posi[g][i]]];
    return r;
}
Row m[8];
int path[12],limit;
L visited=0;
vector<Row> targets;
vector<bool> found;
void visit(const Row& x,int d){
    visited++;
    L h=hashrow(x);
    int slot=h&(N-1);
    while(table[slot].key){
        auto& a=table[slot];
        if(a.key==h&&!found[a.id]&&mix(targets[a.id],a.action)==x){
            found[a.id]=true;
            cout<<a.id<<" "<<a.action<<" ";
            for(int j=0;j<d;j++)cout<<path[j];
            cout<<"\n";
        }
        slot=(slot+1)&(N-1);
    }
    if(d==limit)return;
    for(int i=0;i<8;i++)if((i%4)!=(path[d-1]%4)){
        Row r;
        for(int j=0;j<60;j++)r[j]=x[m[i][j]];
        path[d]=i;
        visit(r,d+1);
    }
}
int main(){
    int n;cin>>limit>>n;
    if(limit<1||limit>11||n>8500)abort();
    auto root=readrow();
    for(auto& a:m)a=readrow();
    for(int j=0;j<576;j++){posi[j]=readrow();col[j]=readrow();}
    found.resize(n);
    int pop=0;
    for(int i=0;i<n;i++){
        targets.push_back(readrow());
        for(int j=0;j<576;j++){
            auto r=mix(targets[i],j);
            L h=hashrow(r);
            int slot=h&(N-1);
            while(table[slot].key){
                auto& a=table[slot];
                if(a.key==h&&mix(targets[a.id],a.action)==r)break;
                slot=(slot+1)&(N-1);
            }
            if(!table[slot].key){
                table[slot]={h,U(i),U(j)};
                ++pop;
            }
        }
    }
    if(pop!=n*96)abort();
    Row x;
    for(int j=0;j<60;j++)x[j]=root[m[0][j]];
    path[0]=0;visit(x,1);
    cerr<<"paired paths "<<visited<<" images "<<pop<<"\n";
}
