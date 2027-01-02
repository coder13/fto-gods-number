#include <array>
#include <vector>
#include <fstream>
#include <iostream>
#include <cassert>
#include <cstdint>
#include <unordered_map>
using namespace std;
using u=unsigned char;using P=array<u,60>;using Q=array<u,36>;
P m[16],fr[12],core[11520],tr,prod[4096];u face;
int si[12]={36,37,38,39,40,41,42,43,44,51,52,53};
int ti[12]={45,46,47,48,49,50,54,55,56,57,58,59};
uint64_t code(const P& x){uint64_t v=0;for(int j:ti)v=8*v+x[j]-36;return v;}
P mul(const P&a,const P&b){P c;for(int i=0;i<60;i++)c[i]=a[b[i]];return c;}
template<class T>void readv(istream& in,T& t){in.read((char*)&t,sizeof t);assert(in);}
int main(int argc,char**argv){
 ifstream f(argv[1],ios::binary);assert(f);readv(f,m);readv(f,fr);readv(f,core);
 for(int i=0;i<4096;i++)prod[i]=mul(m[i>>8],mul(m[(i>>4)&15],m[i&15]));
 for(int j=0;j<2;j++){
  u edges[12];Q b[4096];readv(f,face);readv(f,tr);readv(f,edges);readv(f,b);
  unordered_map<uint64_t,vector<int>> target;
  for(int i=0;i<4096;i++){P st{};copy(b[i].begin(),b[i].end(),st.begin()+24);target[code(st)].push_back(i);}
  ifstream list(argv[2+j],ios::binary);assert(list);
  uint64_t tok;int prefix=0,lookups=0,total=0;
  while(list.read((char*)&tok,8)){
    int n=tok>>60;assert(n<=13);int r=(tok&((1ULL<<60)-1))>>(4*n);assert(r<12);P x=fr[r];
    while(n>=3){n-=3;x=mul(x,prod[(tok>>(4*n))&4095]);}
    while(n){--n;x=mul(x,m[(tok>>(4*n))&15]);}
    assert(equal(x.begin()+24,x.begin()+36,edges));total++;
    P y=mul(mul(x,m[face]),tr);
    auto it=target.find(code(y));if(it==target.end())continue;
    prefix++;
    for(int k:it->second){
       lookups++;
       assert(equal(y.begin()+24,y.begin()+36,b[k].begin()));
       for(int t=0;t<11520;t++){
         bool good=true;for(int z:si)if(y[core[t][z]]!=b[k][z-24]){good=false;break;}
         if(good)cout<<j<<" "<<tok<<" "<<k<<" "<<t<<endl;
       }
    }
  }
  cerr<<j<<" total "<<total<<" B-centre hits "<<prefix<<" tables "<<lookups<<endl;
 }
}
