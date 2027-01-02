// Histogram of commuting full labelled A/B actions, using disjoint supports.
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using P=array<uint8_t,60>;
using M=bitset<81>;
bool comm(const P&a,const P&b,const vector<int>&sites) {
    for(int i:sites)if(a[b[i]]!=b[a[i]])return false;
    return true;
}
int main(){
    vector<int>s0(12),s1(12),edge(12),corner(24);
    for(int i=0;i<24;i++)corner[i]=i;
    for(int i=0;i<12;i++)edge[i]=24+i; // site lists supplied below
    for(int i=0;i<12;i++){int n;if(!(cin>>n))return 1;s0[i]=n;}
    for(int i=0;i<12;i++){int n;if(!(cin>>n))return 1;s1[i]=n;}
    cin.get(); // newline before binary payload
    vector<P> ac(11520),at(81),bc(11520),bt(81);
    for(auto v:{&ac,&at,&bc,&bt})for(auto &p:*v)cin.read((char*)p.data(),60);
    vector<uint8_t> da(933120),db(933120);
    cin.read((char*)da.data(),da.size());cin.read((char*)db.data(),db.size());
    if(!cin)return 2;
    vector<M> ca_bt(11520),at_cb(11520),tt(81);
    for(int c=0;c<11520;c++)for(int t=0;t<81;t++){
        ca_bt[c][t]=comm(ac[c],bt[t],s0);
        at_cb[c][t]=comm(at[t],bc[c],s1);
    }
    for(int t=0;t<81;t++)for(int u=0;u<81;u++)tt[t][u]=comm(at[t],bt[u],edge);
    vector<array<M,12>> bp(11520);
    for(int c=0;c<11520;c++)for(int t=0;t<81;t++)bp[c][db[81*c+t]][t]=1;
    uint64_t hist[23]={},matrix[12][12]={},pairs=0,cornerpairs=0;
    for(int c=0;c<11520;c++)for(int d=0;d<11520;d++){
        if(!comm(ac[c],bc[d],corner))continue;
        cornerpairs++;
        for(int t=0;t<81;t++)if(at_cb[d][t]){
            M ok=ca_bt[c]&tt[t];
            if(ok.none())continue;
            int x=da[81*c+t];
            for(int y=0;y<12;y++)if(x+y<=22){
                uint64_t n=(ok&bp[d][y]).count();
                hist[x+y]+=n;matrix[x][y]+=n;pairs+=n;
            }
        }
    }
    // Remove pairs where either full action is identity.
    for(int d=0;d<12;d++){
        uint64_t ha=0,hb=0;
        for(auto v:da)ha+=v==d;
        for(auto v:db)hb+=v==d;
        uint64_t sub=ha+hb-(d==0?1:0);
        if(hist[d]<sub)return 3;
        hist[d]-=sub;pairs-=sub;
        if(d==0){matrix[0][0]=0;}
        else {matrix[d][0]-=ha;matrix[0][d]-=hb;}
    }
    cerr<<"corner_pairs "<<cornerpairs<<" nonidentity_commuting_pairs "<<pairs<<"\n";
    for(int d=0;d<=22;d++)cout<<hist[d]<<' ';
    for(auto &row:matrix)for(auto v:row)cout<<v<<' ';
}
