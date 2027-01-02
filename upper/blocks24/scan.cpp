// Classify reduced words with both ends outside the A checkerboard.
// Only the projected site permutations matter, since K includes all corners.
#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
using namespace std;
using P=array<uint8_t,36>;
P m[16],id;
int opposite[8];
int limit;
string word;

// Triple i is identified with 3i..3i+2 in forward pullback order.
// Equivalence on the four triples is closed under the new permutation.
inline int closure(const uint8_t *p){
    int mask[4]={1,2,4,8};
    for(int i=0;i<12;i+=3){
        int x=p[i]/3, y=p[i+1]/3, z=p[i+2]/3;
        mask[x]|=1<<y|1<<z; mask[y]|=1<<x; mask[z]|=1<<x;
    }
    if(mask[0]+mask[1]+mask[2]+mask[3]==15)return 1111;
    for(;;){
        for(int k=0;k<4;k++)for(int i=0;i<4;i++)if(mask[i]>>k&1)mask[i]|=mask[k];
        if(mask[0]==15)return 4;
        bool change=false;
        for(int i=0;i<4;i++)for(int j=i+1;j<4;j++)if(mask[i]>>j&1){
            int a=p[3*i]/3,b=p[3*j]/3;
            if(!(mask[a]>>b&1)){mask[a]|=1<<b;mask[b]|=1<<a;change=true;}
        }
        if(!change)break;
    }
    int n=0,maxsize=0;
    for(int i=0;i<4;i++){
        if(mask[i]>>i&1 && !(mask[i]&((1<<i)-1)))n++;
        maxsize=max(maxsize,__builtin_popcount(mask[i]));
    }
    return n==3?211:maxsize==3?31:22;
}

int trit(const uint8_t *p){
    int v=0;
    for(int i=9;i>=0;i-=3){
        if(p[i]/3!=i/3||p[i+1]!=i+(p[i]+1)%3||p[i+2]!=i+(p[i]+2)%3)return -1;
        v=v*3+p[i]%3;
    }
    return v;
}
int pairing(const uint8_t *p){
    int odd=0;
    for(int i=0;i<12;i+=2){
        if(p[i+1]!=(p[i]^1))return 2;
        for(int j=0;j<i;j+=2)odd^=p[j]>p[i];
    }
    return odd;
}
static uint64_t counters[8][5][5][3][4]{};
int idx(int s){return s==4?0:s==31?1:s==22?2:s==211?3:4;}
void classify(const P& x){
    uint8_t ac[12];
    for(int i=0;i<12;i++)ac[i]=x[i+12]-12;
    int e=closure(&x[0]),a=closure(ac),b=pairing(&x[24]);
    int code=0;
    if(e==1111&&a==1111){
        int t=trit(&x[0]),v=trit(ac);
        code=t<0||v<0?3:t!=v?2:1;
    }
    auto &n=counters[word.size()][idx(e)][idx(a)][b][code];
    if(n++==0){
        auto k=to_string(word.size())+" "+to_string(e)+" "+to_string(a)+" "+to_string(b)+" "+to_string(code);
        cout<<"example "<<k<<" "<<word<<'\n';
    }
}
inline bool A(int i){return (39>>(i&7))&1;}
void visit(const P& s,int prev){
    bool last=int(word.size())+1==limit;
    for(int i=0;i<16;i++){
        int f=i&7;
        if((last||prev<0)&&A(i))continue;
        if(prev>=0&&(prev==f||(opposite[prev]==f&&!A(prev))))continue;
        P v;
        for(int k=0;k<36;k++)v[k]=s[m[i][k]];
        word.push_back("0123456789abcdef"[i]);
        if(!A(i))classify(v);
        if(!last)visit(v,f);
        word.pop_back();
    }
}
int main(int argc,char**argv){
    if(argc!=2||(limit=atoi(argv[1]))>7||limit<1)return 2;
    for(int i=0;i<36;i++)id[i]=i;
    cin.read((char*)m,sizeof(m));
    for(int &i:opposite)if(!(cin>>i))throw runtime_error("bad input");
    visit(id,-1);
    for(int d=1;d<=limit;d++)for(int i:{4,31,22,211,1111})for(int j:{4,31,22,211,1111})
        for(int k=0;k<3;k++)for(int t=0;t<4;t++){
            auto v=counters[d][idx(i)][idx(j)][k][t];
            if(v)cout<<"count "<<d<<" "<<i<<" "<<j<<" "<<k<<" "<<t<<" "<<v<<'\n';
        }
}
