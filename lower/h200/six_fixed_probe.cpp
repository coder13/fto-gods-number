#include <iostream>
#include <array>
#include <vector>
#include <cstdint>
#include <algorithm>
using namespace std;
using R=array<uint8_t,60>;
using L=uint64_t;
R solved,p,c,perm[16],id;
int ok[256],opp[16];
constexpr int N=1<<20;
struct Entry {L h; R x; int next; unsigned code; int n;};
vector<Entry> tab;
int slots[N],path[16];
R get(){
    R t;
    for(auto& x:t){int i;cin>>i;x=i;}
    return t;
}
R mul(const R& a,const R& b){
    R c;
    for(int i=0;i<60;i++)c[i]=a[b[i]];
    return c;
}
R inv(const R& a){
    R c;
    for(int i=0;i<60;i++)c[a[i]]=i;
    return c;
}
L hashkey(const R& x){
    R a=inv(x);
    L h=0;
    for(int i=24;i<36;i++)h=h*16+(a[p[x[i]]]-24);
    for(int i=0;i<24;i+=4)h=h*31+a[p[x[i]]];
    return ((h^(h>>29))*0x9e3779b97f4a7c15ULL)>>8;
}
long long visited=0,joins=0;
void search(const R& x,int n,int last,bool left,unsigned code,int len){
    if(n&&(!left||n<=6)){
        L h=hashkey(x);
        int &k=slots[h&(N-1)];
        if(left){
            tab.push_back({h,x,k,code,n});
            k=int(tab.size()-1);
        }else if(n==len && opp[path[0]]!=path[1]){
            ++visited;
            for(int j=k;j!=-1;j=tab[j].next){
                auto &e=tab[j];
                if(e.h!=h||!ok[16*((e.code>>(4*(e.n-1)))&15)+(last^8)])continue;
                ++joins;
                R r=mul(e.x,inv(x)),a=mul(solved,r);
                if(mul(c,mul(a,p))!=a)continue;
                string d="0123456789abcdef";
                for(int l=0;l<e.n;l++)cout<<d[(e.code>>(4*l))&15];
                for(int l=n-1;l>=0;l--)cout<<d[path[l]^8];
                cout<<" "<<(mul(p,r)==mul(r,p))<<"\n";
            }
        }
    }
    if(n==(left?6:len))return;
    for(int m=0;m<16;m++){
        if(!n && left && m)continue;
        if(n&&(left?!ok[16*last+m]:!ok[16*(m^8)+(last^8)]))continue;
        if(!left && n==1 && opp[last]==m)continue;
        path[n]=m;
        search(mul(x,perm[m]),n+1,m,left,code|(m<<(4*n)),len);
    }
}
int main(){
    solved=get();p=get();c=get();
    for(auto& a:perm)a=get();
    for(auto& a:ok)cin>>a;
    for(auto& a:opp)cin>>a;
    int len;cin>>len;
    if(!cin||len>7||len<5)abort();
    for(int i=0;i<60;i++)id[i]=i;
    fill(slots,slots+N,-1);
    search(id,0,0,true,0,len);
    search(id,0,0,false,0,len);
    cerr<<"rows "<<tab.size()<<" visited "<<visited<<" joins "<<joins<<"\n";
}
