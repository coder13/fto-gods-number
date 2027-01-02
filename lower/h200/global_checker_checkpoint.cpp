// Enumerate centre-preserving corner/edge actions by matching half routes.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <stdexcept>
#include <vector>
using namespace std;
using U=uint64_t;
using Perm=array<uint8_t,36>;
using Key=array<uint8_t,36>;
using Row=array<int,24>;
struct Record { U center; Perm action; uint8_t depth; };
array<Perm,16> moves_;
array<Row,16> cp;
array<array<int,16>,16> allow_;
array<array<array<U,256>,6>,16> lut;
array<Perm,12> restore;
array<U,12> initial;
vector<Record> records;
vector<Key> out11,out12;
Perm identity_(){
 Perm p{};for(int i=0;i<36;i++)p[i]=i;return p;
}
Perm mul(const Perm&a,const Perm&b){
 Perm p{};for(int i=0;i<36;i++)p[i]=a[b[i]];return p;
}
Perm inv(const Perm&a){
 Perm p{};for(int i=0;i<36;i++)p[a[i]]=i;return p;
}
U advance_(U s,int m){
 U t=0;for(int j=0;j<6;j++)t|=lut[m][j][(s>>(8*j))&255];return t;
}
int leftDepth=6,rightDepth=6,frameCount=12, maxTotal=12;
void collect(U c,const Perm&p,int last,int d){
 records.push_back({c,p,uint8_t(d)});
 if(d==leftDepth)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  collect(advance_(c,m),mul(p,moves_[m]),m,d+1);
}
void query(U c,const Perm&p,int last,int d,int f){
 auto lo=lower_bound(records.begin(),records.end(),c,
  [](const Record&a,U b){return a.center<b;});
 auto hi=upper_bound(lo,records.end(),c,
  [](U a,const Record&b){return a<b.center;});
 if(lo!=hi){
  // h = q p^-1 r. Its centre colours are solved by the match.
  Perm suffix=mul(inv(p),restore[f]);
  for(auto it=lo;it!=hi;++it){
   Key h=mul(it->action,suffix);
   out12.push_back(h);
   if(it->depth+d<maxTotal)out11.push_back(h);
  }
 }
 if(d==rightDepth)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  query(advance_(c,m),mul(p,moves_[m]),m,d+1,f);
}
int main(int argc,char**argv){
 cin>>leftDepth>>rightDepth>>frameCount>>maxTotal;
 if(!cin||leftDepth<0||leftDepth>6||rightDepth<0||rightDepth>6||
    frameCount<1||frameCount>12||maxTotal!=leftDepth+rightDepth)throw runtime_error("parameters");
 auto readperm=[](Perm&p){
  array<int,36> seen{};for(auto &x:p){int v;cin>>v;
   if(!cin||v<0||v>=36||seen[v]++)throw runtime_error("perm");x=v;}
 };
 for(auto &p:moves_)readperm(p);
 for(auto &p:cp){
  array<int,24> seen{};for(int &v:p){cin>>v;if(!cin||v<0||v>=24||seen[v]++)
   throw runtime_error("center perm");}
 }
 for(auto &r:allow_)for(int &v:r){cin>>v;if(!cin||(v!=0&&v!=1))throw runtime_error("grammar");}
 for(int f=0;f<frameCount;f++){cin>>initial[f];readperm(restore[f]);}
 U goal;cin>>goal;if(!cin)throw runtime_error("goal");
 for(int m=0;m<16;m++)for(int j=0;j<6;j++)for(int v=0;v<256;v++){
  U out=0;
  for(int k=0;k<24;k++)if(cp[m][k]/4==j)
   out|=U((v>>(2*(cp[m][k]%4)))&3)<<(2*k);
  lut[m][j][v]=out;
 }
 records.reserve(6300000);
 collect(goal,identity_(),16,0);
 sort(records.begin(),records.end(),[](const Record&a,const Record&b){return a.center<b.center;});
 for(int f=0;f<frameCount;f++)query(initial[f],identity_(),16,0,f);
 auto unique_count=[](vector<Key>&v){
  sort(v.begin(),v.end());return size_t(unique(v.begin(),v.end())-v.begin());
 };
 auto n11=unique_count(out11),n12=unique_count(out12);
 auto fingerprint=[](const vector<Key>&v,size_t n){
  U sum=0,x=0;
  for(size_t i=0;i<n;i++){
   U h=1469598103934665603ULL;
   for(auto b:v[i]){h^=b;h*=1099511628211ULL;}
   sum+=h;x^=h;
  }
  return pair<U,U>{sum,x};
 };
 if(argc==3){
  auto save=[](const char*path,const vector<Key>&v,size_t n){
   ofstream f(path,ios::binary);if(!f)throw runtime_error("output");
   for(size_t i=0;i<n;i++)f.write(reinterpret_cast<const char*>(v[i].data()),36);
   if(!f)throw runtime_error("write");
  };
  save(argv[1],out11,n11);save(argv[2],out12,n12);
 }
 auto a=fingerprint(out11,n11),b=fingerprint(out12,n12);
 cout<<"{\"half_records\":"<<records.size()<<",\"pairs_le11\":"<<out11.size()
     <<",\"pairs_le12\":"<<out12.size()<<",\"actions_le11\":"<<n11
     <<",\"actions_le12\":"<<n12
     <<",\"fingerprints\":[\""<<a.first<<"\",\""<<a.second
     <<"\",\""<<b.first<<"\",\""<<b.second<<"\"]}\n";
}
