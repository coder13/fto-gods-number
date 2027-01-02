// Enumerate all meeting pairs of independently normalized physical body halves.
// Input consists of the 36-site move pulls, grammar, target and goal bodies.
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Body=array<unsigned char,36>;
struct Hash {
 size_t operator()(const Body& b) const {
  uint64_t h=1469598103934665603ULL;
  for(auto x:b){h^=x;h*=1099511628211ULL;}return h;
 }
};
struct Word {uint32_t bits; unsigned char len;};
int pull[16][36],allow_[16][16],depth;
Body target,goals[12];
unordered_map<Body,vector<Word>,Hash> left_;
uint64_t matches=0,nodes=0;
Body advance_(const Body& b,int m){
 Body out;for(int j=0;j<36;j++)out[j]=b[pull[m][j]];return out;
}
void build(const Body& b,int last,int d,uint32_t w){
 left_[b].push_back(Word{w,(unsigned char)d});
 if(d==depth)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  build(advance_(b,m),m,d+1,w|(uint32_t(m)<<(4*d)));
}
void query(const Body& b,int f,int last,int d,uint32_t w){
 ++nodes;
 auto it=left_.find(b);
 if(it!=left_.end())for(auto a:it->second){
  if(++matches>100000){cerr<<"match cap exceeded\n";exit(12);}
  cout<<f<<" "<<int(a.len)<<" "<<a.bits<<" "<<d<<" "<<w<<"\n";
 }
 if(d==depth)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  query(advance_(b,m),f,m,d+1,w|(uint32_t(m)<<(4*d)));
}
int main(){
 cin>>depth;if(depth<0||depth>5)return 2;
 for(auto& row:pull)for(auto& x:row)cin>>x;
 for(auto& row:allow_)for(auto& x:row)cin>>x;
 int x;for(auto& v:target){cin>>x;v=x;}
 for(auto& g:goals)for(auto& v:g){cin>>x;v=x;}
 if(!cin)return 3;
 for(auto& row:pull)for(auto x:row)if(x<0||x>=36)return 4;
 build(target,16,0,0);
 for(int f=0;f<12;f++)query(goals[f],f,16,0,0);
 cerr<<"left_keys "<<left_.size()<<" right_nodes "<<nodes<<" matches "<<matches<<"\n";
}
