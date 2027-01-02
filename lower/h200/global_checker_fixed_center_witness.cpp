// A short witness for a specified named-centre alignment.
// Input format is global_checker_center_return.py's 6+5 input.
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using U=uint64_t;
using Row=array<int,24>;
array<Row,16> perm;
array<array<int,16>,16> allow_;
array<array<array<U,256>,6>,16> lut;
U advance_(U s,int m) {
 U t=0;
 for(int j=0;j<6;j++)t|=lut[m][j][(s>>(8*j))&255];
 return t;
}
struct Entry{U count,word;int depth;array<U,7> byDepth{};};
unordered_map<U,Entry> small;
void collect(U s,int last,int d,U w) {
 auto [it,fresh]=small.emplace(s,Entry{0,w,d});
 ++it->second.count;++it->second.byDepth[d];
 if(d<it->second.depth){it->second.word=w;it->second.depth=d;}
 if(d==6)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  collect(advance_(s,m),m,d+1,w|(U(m)<<(4*d)));
}
struct Best {U count=0,left=0,right=0;int dl=0,dr=0,budget=99;array<U,12> byDepth{};};
Best best;
unordered_set<U> wanted;
unordered_map<U,vector<pair<U,int>>> words;
void query(U s,int last,int d,U w) {
 auto it=small.find(s);
 if(it!=small.end()){
  const auto &e=it->second;best.count+=e.count;wanted.insert(s);
  for(int k=0;k<=6;k++)best.byDepth[k+d]+=e.byDepth[k];
  if(e.depth+d<best.budget){
   best.left=e.word;best.dl=e.depth;best.right=w;best.dr=d;best.budget=e.depth+d;
  }
 }
 if(d==5)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  query(advance_(s,m),m,d+1,w|(U(m)<<(4*d)));
}
void collectMatches(U s,int last,int d,U w) {
 if(wanted.count(s))words[s].push_back({w,d});
 if(d==6)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  collectMatches(advance_(s,m),m,d+1,w|(U(m)<<(4*d)));
}
void emit(U s,int last,int d,U w,int frame) {
 auto it=words.find(s);
 if(it!=words.end())for(auto [v,n]:it->second)
  cout<<"P "<<frame<<" "<<v<<" "<<n<<" "<<w<<" "<<d<<"\n";
 if(d==5)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  emit(advance_(s,m),m,d+1,w|(U(m)<<(4*d)),frame);
}
int main(){
 int l,r;cin>>l>>r;if(l!=6||r!=5)return 1;
 for(auto &p:perm)for(int &v:p)cin>>v;
 for(auto &row:allow_)for(int &v:row)cin>>v;
 for(int m=0;m<16;m++)for(int j=0;j<6;j++)for(int v=0;v<256;v++){
  U out=0;
  for(int k=0;k<24;k++)if(perm[m][k]/4==j)
   out|=U((v>>(2*(perm[m][k]%4)))&3)<<(2*k);
  lut[m][j][v]=out;
 }
 int n;U target;cin>>n>>target;if(n<1||n>12)return 2;
 collect(target,16,0,0);
 vector<U> frames(n);
 for(int f=0;f<n;f++){
  U frame;cin>>frame;frames[f]=frame;best=Best{};query(frame,16,0,0);
  cout<<f<<" "<<best.count<<" "<<best.budget<<" "<<best.left<<" "<<best.dl
      <<" "<<best.right<<" "<<best.dr;
  for(U c:best.byDepth)cout<<" "<<c;cout<<"\n";
 }
 collectMatches(target,16,0,0);
 for(int f=0;f<n;f++)emit(frames[f],16,0,0,f);
}
