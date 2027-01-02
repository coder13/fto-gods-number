// Projected openings meet reverse interruption sequences. A match is a
// fingerprint candidate only. The driver reconstructs exact physical equality.
#include <array>
#include <algorithm>
#include <iostream>
#include <vector>
#include <cstdint>
using namespace std;
using P=array<unsigned char,24>;
P m[16],tr[81],start,target;
unsigned char label[12][60],norm[4096];
int ring[4][3],axis[16],fs[]={0,1,2,5,8,9,10,13};
unsigned char ok[256];
P applyp(const P& x,const P& y){P z;for(int i=0;i<24;i++)z[i]=x[y[i]];return z;}
template<class T>void readrow(T& a){for(auto& i:a){int x;if(!(cin>>x))exit(2);i=x;}}
uint64_t key(const P& x){
    uint64_t best=~0ULL;
    for(int f:ring[0]){
        auto l=label[x[f]-24]; int j=0;
        for(auto& r:ring){
            int a=l[x[r[0]]],b=l[x[r[1]]],c=l[x[r[2]]];
            j=4*j+(a<b&&a<c?0:b<c?1:2);
        }
        auto& p=tr[norm[j]];
        uint64_t v=1469598103934665603ULL;
        for(auto k:p)v=(v^l[x[k]])*1099511628211ULL;
        best=min(best,v);
    }
    return best;
}
struct Row{uint64_t k;unsigned w;bool operator<(const Row& b)const{return k<b.k;}};
vector<Row> bank;
vector<unsigned char> filter(1<<24);
vector<pair<P,int>> steps;
int depth=6;
bool build=false;
vector<unsigned char> bits;
bool maybe(uint64_t h){
    for(int j:{0,19,37}){
        unsigned i=(h>>j)&((1u<<27)-1);
        if(build)bits[i>>3]|=1<<(i&7);
        else if(!(bits[i>>3]>>(i&7)&1))return false;
    }
    return true;
}
void push(const P& x,unsigned w,int d,int last){
    if(depth==4&&d==4){
        for(auto& st:steps){
            auto h=key(applyp(x,st.first));
            if(maybe(h)){bank.push_back({h,w*2048+unsigned(st.second)});filter[h&(filter.size()-1)]=1;}
        }
        return;
    }
    if((depth==6||d==7)&&(!d||axis[last]<4)){
        auto h=key(x);if(depth==7&&!maybe(h))return;bank.push_back({h,w});filter[h&(filter.size()-1)]=1;
    }
    if(d==depth)return;
    for(int i=0;i<16;i++)if((!d||ok[last*16+i])&&(d<depth-1||axis[i]<4))
        push(applyp(x,m[i]),w*16+i,d+1,i);
}

unsigned long long tested[4]={};
void back(const P& x,uint64_t w,int d){
    tested[d]++;
    auto h=key(x);
    if(build)maybe(h);
    else if(filter[h&(filter.size()-1)]){
        auto it=lower_bound(bank.begin(),bank.end(),Row{h,0});
        for(;it!=bank.end()&&it->k==h;++it)cout<<d<<" "<<w<<" "<<it->w<<"\n";
    }
    if(d<3)for(auto& st:steps)back(applyp(x,st.first),w*2048+st.second,d+1);
}
int main(int argc,char** argv){
    for(auto& p:m)readrow(p);
    for(auto& p:tr)readrow(p);
    for(auto& p:label)readrow(p);
    for(auto& p:ring)readrow(p);
    readrow(ok);readrow(start);readrow(target);
    for(int i=0;i<16;i++)axis[i]=find(fs,fs+4,i%8)-fs;
    fill(begin(norm),end(norm),255);
    for(int i=0;i<81;i++){
        int j=0;
        for(auto& r:ring)j=4*j+int(find(r,r+3,tr[i][r[0]])-r);
        if(norm[j]!=255)return 3;
        norm[j]=i;
    }
    for(int a:fs)for(int i=0;i<81;i++){
        bool skip=false;
        for(auto& r:ring)if(tr[i][r[0]]!=r[0]&&m[a][r[0]]==r[0]&&m[a][r[1]]==r[1]&&m[a][r[2]]==r[2])skip=true;
        if(!skip)steps.push_back({applyp(tr[i],m[a]),16*i+a});
    }
    if(steps.size()!=216)return 4;
    if(argc>1){
        depth=argv[1][2]=='f'?4:7;bits.resize(1<<24);build=true;back(target,0,0);build=false;
        fill(begin(tested),end(tested),0);
    }
    bank.reserve(depth==6?3300000:300000);
    if(argc==3 && string(argv[1])=="--batch"){
        for(char ch:string(argv[2])){
            int a=string("0123456789abcdef").find(ch);
            if(a<0||a>=16)return 5;
            for(int i=0;i<16;i++)if(ok[16*a+i])
                push(applyp(applyp(start,m[a]),m[i]),16*a+i,1,i);
        }
    }else push(start,1,0,0);
    sort(bank.begin(),bank.end());
    back(target,0,0);
    cerr<<"opening count "<<bank.size()<<" reverse";
    for(auto n:tested)cerr<<" "<<n;
    cerr<<"\n";
}
